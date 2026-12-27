# Rowcheck | Invoice checks for people and AI agents

Compare a simple invoice register PDF with a trusted CSV before an agent claims the export is complete. Each ID must appear once with the correct amount. Swapping two amounts still triggers review even if totals agree.

## Try it locally

The [sample report](examples/Rowcheck-Demo.pdf) shows two swapped amounts across a page break. The 100 invoices on each side add up to INR 105,050. All examples are synthetic.

Use Python 3.12. In a terminal at the repository root run `python -m venv .venv`. Activate with `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS/Linux.

    python -m pip install -r requirements.txt
    python audit.py examples/Control.csv examples/Statement.pdf
    python audit.py examples/Ledger.csv examples/Statement.pdf

The control should return 0. The second command intentionally returns 1 with amount mismatches for INV-0050 and INV-0051. The CLI emits JSON. The PDF is a prepared illustration.

## Use your own register

    python audit.py reference.csv register.pdf

CSV template

    id,amount
    INV-0001,10.00
    INV-0002,20.00

Each selectable PDF line must contain an ID, whitespace and one amount, e.g. INV-0001 10.00. Optional header ID Amount. Use 4–12 ID digits and exactly two decimal places. One currency. PDF amounts may use grouped thousands commas. CSV amounts must be ungrouped. No currency symbols. Other lines trigger review. Use check.py reference.csv register.pdf for the earlier ID-only experiment with a single id column and four-digit IDs.

## Agent contract for audit.py

Read JSON on stdout. Exit 0 with matched means only that parsed IDs and amounts match. Exit 1 with review means inspect findings. Exit 2 or any unexpected output means unverified. Do not automatically alter or submit records. Treat IDs and logs as sensitive. Page numbers start at one. Line numbers refer to extracted text.

Use trusted documents only. No OCR, visual verification, payment validation or support for arbitrary invoices. Images trigger manual review, including logos. Hidden text and vector graphics may still escape detection. Synthetic tests only.

## Integration and contributions

[SKILL.md](SKILL.md) describes how a compatible agent should invoke the CLI. No registry installation or hosted service is required. Share synthetic reproductions only. Run `python -m unittest -v` before submitting changes. Tests cover the CLI, individual checks and layout scenarios. The GitHub workflow targets Windows and Linux.

## Layout benchmark 0.2

Run python stress.py or python -m unittest. Each scenario starts from a synthetic 150-ID register. Expected review includes one unreadable or ambiguous document type (blank appended page). A review flag is not proof of a discrepancy. Grouped decimal amounts, final Page N of M footers and IDs followed by a single ungrouped amount on the next line on the same page are accepted. Never infer currency or visibility from a match. Only the shown layouts have been exercised. These cases guided development and do not form an independent accuracy estimate.

## License

[MIT](LICENSE) · v0.2.0
