"""Compare unique IDs in a trusted CSV against selectable PDF text."""
import argparse, csv, json, re
from collections import Counter
import pdfplumber

def check(source, output):
    with open(source, encoding='utf-8-sig', newline='') as f:
        ids = [row['id'] for row in csv.DictReader(f)]
    if not ids or len(set(ids)) != len(ids) or any(not re.fullmatch(r'INV-[0-9]{4}', x or '') for x in ids):
        raise ValueError('Expected unique INV-0000 style IDs in CSV column id')
    with pdfplumber.open(output) as pdf:
        pages = [p.extract_text() or '' for p in pdf.pages]
    seen = Counter(re.findall(r'\bINV-[0-9]{4}\b', '\n'.join(pages)))
    expected = Counter(ids)
    return dict(missing=list((expected-seen).elements()), extra_occurrences=list((seen-expected).elements()),
                pages_without_text=[i for i,p in enumerate(pages,1) if not p.strip()])

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv')
    parser.add_argument('pdf')
    args=parser.parse_args()
    result=check(args.csv,args.pdf)
    print(json.dumps(result))
    raise SystemExit(int(any(result.values())))
