import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import qbo_validator  # noqa: E402


VALID_QBO = """OFXHEADER:100
DATA:OFXSGML
VERSION:102
<OFX>
<SIGNONMSGSRSV1><SONRS><INTU.BID>2430</SONRS></SIGNONMSGSRSV1>
<BANKMSGSRSV1><STMTTRNRS><STMTRS><BANKTRANLIST>
<STMTTRN>
<TRNTYPE>CREDIT
<DTPOSTED>20260305120000
<TRNAMT>8450.00
<FITID>20260305-845000-001
<NAME>STRIPE PAYOUT
</STMTTRN>
<STMTTRN>
<TRNTYPE>DEBIT
<DTPOSTED>20260312120000
<TRNAMT>-1923.32
<FITID>20260312-192332-002
<NAME>AWS CLOUD SERVICES
</STMTTRN>
</BANKTRANLIST></STMTRS></STMTTRNRS></BANKMSGSRSV1>
</OFX>
"""


class TestQboValidator(unittest.TestCase):
    def _write_temp(self, content: str, suffix: str) -> str:
        fd, path = tempfile.mkstemp(suffix=suffix)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        self.addCleanup(lambda p=path: os.path.exists(p) and os.remove(p))
        return path

    def test_valid_qbo_and_reconciled_balance(self):
        sample = ROOT / "samples" / "sample_valid.qbo"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_qbo(str(sample), opening=14820.50, closing=21347.18)
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("RECONCILED", out)
        self.assertIn("VALID QuickBooks (.qbo)", out)

    def test_missing_ofxheader_and_intu_bid_fails(self):
        bad = VALID_QBO.replace("OFXHEADER:100\n", "").replace("<INTU.BID>2430", "")
        path = self._write_temp(bad, ".qbo")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_qbo(path)
        out = buf.getvalue()
        self.assertEqual(rc, 1)
        self.assertIn("Missing OFXHEADER:100", out)
        self.assertIn("Missing <INTU.BID>", out)

    def test_duplicate_fitid_detected(self):
        dup = VALID_QBO.replace("20260312-192332-002", "20260305-845000-001")
        path = self._write_temp(dup, ".qbo")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_qbo(path)
        out = buf.getvalue()
        self.assertEqual(rc, 1)
        self.assertIn("duplicate <FITID> 20260305-845000-001", out)

    def test_balance_mismatch_fails(self):
        path = self._write_temp(VALID_QBO, ".qbo")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_qbo(path, opening=14820.50, closing=21400.00)
        out = buf.getvalue()
        self.assertEqual(rc, 1)
        self.assertIn("MISMATCH", out)
        self.assertIn("Balance reconciliation mismatch", out)

    def test_invalid_date_and_missing_amount_fails(self):
        bad = VALID_QBO.replace("<DTPOSTED>20260305120000", "<DTPOSTED>2026-03-05").replace(
            "<TRNAMT>-1923.32", "<TRNAMT>not_a_num"
        )
        path = self._write_temp(bad, ".qbo")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_qbo(path)
        out = buf.getvalue()
        self.assertEqual(rc, 1)
        self.assertIn("invalid or missing <DTPOSTED>", out)
        self.assertIn("invalid or missing <TRNAMT>", out)

    def test_valid_xero_csv(self):
        sample = ROOT / "samples" / "sample_xero.csv"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_xero_csv(str(sample))
        out = buf.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("Transactions: 2", out)
        self.assertIn("+6526.68", out)
        self.assertIn("VALID Xero Bank Statement CSV", out)

    def test_invalid_xero_csv_headers_and_values(self):
        bad_csv = "Date,Amount\n,abc\n"
        path = self._write_temp(bad_csv, ".csv")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = qbo_validator.validate_xero_csv(path)
        out = buf.getvalue()
        self.assertEqual(rc, 1)
        self.assertIn("Missing required Xero column '*Date'", out)
        self.assertIn("Missing required Xero column '*Amount'", out)

    def test_cli_exit_codes(self):
        sample_qbo = ROOT / "samples" / "sample_valid.qbo"
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "qbo_validator.py"),
                str(sample_qbo),
                "--opening",
                "14820.50",
                "--closing",
                "21347.18",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("RECONCILED", proc.stdout)

        sample_csv = ROOT / "samples" / "sample_xero.csv"
        proc_csv = subprocess.run(
            [sys.executable, str(ROOT / "qbo_validator.py"), str(sample_csv)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_csv.returncode, 0, proc_csv.stderr)
        self.assertIn("VALID Xero Bank Statement CSV", proc_csv.stdout)


if __name__ == "__main__":
    unittest.main()
