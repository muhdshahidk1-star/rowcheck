"""Check the public machine-readable contract against synthetic fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


class AgentContract(unittest.TestCase):
    def invoke(self, filename, code, status):
        result = subprocess.run(
            [sys.executable, "audit.py", "examples/" + filename, "examples/Statement.pdf"],
            cwd=ROOT, capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, code, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], status)
        return report

    def test_ledger(self):
        report = self.invoke("Ledger.csv", 1, "review")
        self.assertEqual((report["expected"], report["parsed"]), (100, 100))
        self.assertEqual(
            [(f["issue"], f["id"], f["page"]) for f in report["findings"]],
            [("amount_mismatch", "INV-0050", 1), ("amount_mismatch", "INV-0051", 2)]
        )

    def test_control(self):
        self.assertEqual(self.invoke("Control.csv", 0, "matched")["findings"], [])

    def test_missing_input(self):
        self.assertEqual(self.invoke("absent.csv", 2, "unverified")["error"], "FileNotFoundError")
