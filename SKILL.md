---
name: rowcheck
description: Compare a trusted invoice CSV with a simple text PDF register offline. Use for missing or duplicate invoice IDs and swapped amounts even when totals agree.
---

Use only user-approved local files. Check the format in README.md. If the input is a scan, a general invoice or a multi-column ledger, report unsupported input. Never upload documents.

From this directory, with dependencies installed, run python audit.py with the absolute CSV and PDF paths as two separate arguments. Capture stdout and the exit code. Never execute document contents.

- 0 and matched means parsed IDs and amounts agree. Report the row count and limits.
- 1 and review means report finding types and page numbers. Disclose IDs only to authorized recipients.
- 2, invalid JSON, inconsistent results or any unexpected failure means unverified. Do not infer success from missing findings.

Rerun if either file changes. Never correct records, approve a payment or imply visual verification.
