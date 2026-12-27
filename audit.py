"""Check a simple text invoice register against a trusted CSV offline."""
import argparse
import csv
import json
import re
from collections import defaultdict
from decimal import Decimal

import pdfplumber

ID = re.compile(r'INV-[0-9]{4,12}')
AMOUNT = re.compile(r'-?[0-9]{1,14}\.[0-9]{2}')

def parse(fields):
    if len(fields) != 2 or not ID.fullmatch(fields[0]) or not AMOUNT.fullmatch(fields[1]):
        raise ValueError('Expected INV-0001 and a decimal amount like 12.50')
    return fields[0], Decimal(fields[1])

def audit(source, pdf):
    expected = {}
    with open(source, encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f, strict=True)
        if next(rows, []) != ['id','amount']:
            raise ValueError('CSV header must be id,amount')
        for fields in rows:
            key, value = parse(fields)
            if key in expected:
                raise ValueError('Duplicate reference ID')
            expected[key] = value
    if not expected:
        raise ValueError('Empty reference')

    seen = defaultdict(list)
    flags = []
    with pdfplumber.open(pdf) as doc:
        for page in doc.pages:
            if page.images:
                flags.append(dict(issue='image_content', page=page.page_number))
            text = page.extract_text() or ''
            if not text.strip():
                flags.append(dict(issue='no_text', page=page.page_number))
            lines = text.splitlines()
            consumed = 0
            for line, raw in enumerate(lines, 1):
                if line == consumed:
                    continue
                if raw.strip() == f'Page {page.page_number} of {len(doc.pages)}' and line == len(lines):
                    continue
                fields = raw.split()
                if fields == ['ID','Amount']:
                    continue
                if (len(fields) == 1 and ID.fullmatch(fields[0]) and line < len(lines)
                        and AMOUNT.fullmatch(lines[line].strip())):
                    fields.append(lines[line].strip())
                    consumed = line + 1
                if len(fields) == 2 and re.fullmatch(r'-?[0-9]{1,3}(?:,[0-9]{3})+\.[0-9]{2}', fields[1]):
                    fields[1] = fields[1].replace(',', '')
                try:
                    key, value = parse(fields)
                except ValueError:
                    flags.append(dict(issue='unparsed', page=page.page_number, line=line))
                    continue
                seen[key].append(page.page_number)
                if key not in expected or expected[key] != value:
                    flags.append(dict(issue='unknown_id' if key not in expected else 'amount_mismatch',
                                      id=key, page=page.page_number, line=line))
    for key in sorted(expected.keys() - seen.keys()):
        flags.append(dict(issue='missing', id=key))
    for key, pages in seen.items():
        if len(pages)>1:
            flags.append(dict(issue='duplicate', id=key, pages=pages))
    return dict(status='review' if flags else 'matched', expected=len(expected),
                parsed=sum(map(len, seen.values())), findings=flags)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('pdf')
    args = p.parse_args()
    try:
        result = audit(args.csv, args.pdf)
    except Exception as exc:
        print(json.dumps(dict(status='unverified', error=type(exc).__name__)))
        raise SystemExit(2)
    print(json.dumps(result))
    raise SystemExit(int(bool(result['findings'])))
