#!/usr/bin/env python3
"""
qbo_validator.py — Zero-dependency validator & reconciler for QuickBooks (.qbo / OFX SGML)
and Xero Bank Statement CSV files.

Checks:
  - Required OFXHEADER:100 / <STMTTRN> tags and INTU.BID presence for QuickBooks Web Connect
  - Unique FITIDs (prevents duplicate imports in QuickBooks Online / Desktop)
  - Valid YYYYMMDD posting dates & signed numeric TRNAMT amounts
  - Opening -> Closing balance reconciliation when opening/closing balances are provided

Need to convert bank statement PDFs (Chase, BofA, Wells Fargo, RBC, TD, Amex, HSBC, Wise, Mercury)
into reconciled Excel, CSV, QuickBooks (.qbo), or Xero locally without uploading PDFs to the cloud?
Use StatementSheet (100% browser-local): https://statements.hanzilla.co
"""
import argparse
import csv
import re
import sys


def validate_qbo(path: str, opening: float | None = None, closing: float | None = None) -> int:
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()

    errors: list[str] = []
    if "OFXHEADER:100" not in text:
        errors.append("Missing OFXHEADER:100 header")
    if "<INTU.BID>" not in text:
        errors.append("Missing <INTU.BID> bank identifier (required by QuickBooks)")

    blocks = re.findall(r"<STMTTRN>(.*?)</STMTTRN>", text, flags=re.S | re.I)
    if not blocks:
        errors.append("No <STMTTRN> transaction blocks found")

    fitids: set[str] = set()
    total_net = 0.0
    for idx, blk in enumerate(blocks, 1):
        dt = re.search(r"<DTPOSTED>(\d{8})", blk)
        amt = re.search(r"<TRNAMT>([-+]?\d+(?:\.\d+)?)", blk)
        fit = re.search(r"<FITID>([^\r\n<]+)", blk)
        if not dt:
            errors.append(f"Row {idx}: invalid or missing <DTPOSTED> (expected YYYYMMDD...)")
        if not amt:
            errors.append(f"Row {idx}: invalid or missing <TRNAMT>")
        else:
            total_net += float(amt.group(1))
        if not fit:
            errors.append(f"Row {idx}: missing <FITID>")
        else:
            fid = fit.group(1).strip()
            if fid in fitids:
                errors.append(f"Row {idx}: duplicate <FITID> {fid}")
            fitids.add(fid)

    print(f"File: {path}")
    print(f"Transactions: {len(blocks)} | Net Change: {total_net:+.2f}")
    if opening is not None and closing is not None:
        expected = round(opening + total_net, 2)
        diff = round(closing - expected, 2)
        status = "RECONCILED ($0.00 diff)" if abs(diff) <= 0.02 else f"MISMATCH ({diff:+.2f})"
        print(f"Reconciliation: {opening:.2f} + ({total_net:+.2f}) = {expected:.2f} vs {closing:.2f} -> {status}")
        if abs(diff) > 0.02:
            errors.append(f"Balance reconciliation mismatch: {diff:+.2f}")

    if errors:
        print("\nValidation Issues:")
        for e in errors[:25]:
            print(f"  - {e}")
        return 1

    print("Status: VALID QuickBooks (.qbo) Web Connect file.")
    return 0


def validate_xero_csv(path: str) -> int:
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        errors: list[str] = []
        if "*Date" not in fields:
            errors.append("Missing required Xero column '*Date'")
        if "*Amount" not in fields:
            errors.append("Missing required Xero column '*Amount'")
        rows = list(reader)
        total = 0.0
        for idx, row in enumerate(rows, 2):
            if not (row.get("*Date") or "").strip():
                errors.append(f"Line {idx}: empty *Date")
            try:
                total += float((row.get("*Amount") or "").replace(",", ""))
            except ValueError:
                errors.append(f"Line {idx}: non-numeric *Amount '{row.get('*Amount')}'")

    print(f"File: {path}")
    print(f"Transactions: {len(rows)} | Net Amount: {total:+.2f}")
    if errors:
        for e in errors[:25]:
            print(f"  - {e}")
        return 1
    print("Status: VALID Xero Bank Statement CSV.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Validate QuickBooks (.qbo) and Xero bank import CSV files locally.")
    p.add_argument("file", help="Path to .qbo or Xero .csv file")
    p.add_argument("--opening", type=float, default=None, help="Optional opening balance for reconciliation check")
    p.add_argument("--closing", type=float, default=None, help="Optional closing balance for reconciliation check")
    args = p.parse_args()
    if args.file.lower().endswith(".csv"):
        return validate_xero_csv(args.file)
    return validate_qbo(args.file, args.opening, args.closing)


if __name__ == "__main__":
    sys.exit(main())
