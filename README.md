# qbo-ofx-validator

A zero-dependency Python CLI to validate **QuickBooks Web Connect (`.qbo` / OFX SGML)** and **Xero Bank Statement CSV** files *before* importing them into QuickBooks Online, QuickBooks Desktop, or Xero — catching missing `<INTU.BID>` tags, duplicate `<FITID>`s, broken dates, and opening-to-closing balance discrepancies.

> **Browser Workbench (100% Local, Zero PDF Upload):** Convert both digital and **scanned bank statement PDFs / photos** (via in-browser WASM OCR) into multi-sheet Excel, CSV, QuickBooks `.QBO`, or Xero CSV — with side-by-side PDF page verification, row-by-row running-balance mismatch checks, 1-click sign flip/merge, and **2 clean unwatermarked full-statement exports free**.
> Launch **[StatementSheet (`https://statements.hanzilla.co`)](https://statements.hanzilla.co)** · [StatementSheet vs DocuClipper](https://statements.hanzilla.co/vs/docuclipper) · [Free 7-Day Firm Trial](https://statements.hanzilla.co/?trial=1) · [One-Time Pack ($19, 50 statements)](https://buy.stripe.com/7sYdRb8U92s5dTC6GngQE00) · [Firm Unlimited ($199/yr)](https://buy.stripe.com/4gMcN76M19UxcPy1m3gQE01) (code `FIRM20` for 20% off).

## Quick Usage

```bash
# Validate a QuickBooks .qbo file and reconcile opening -> closing balance
python3 qbo_validator.py statement.qbo --opening 14820.50 --closing 21347.18

# Validate a Xero Bank Statement CSV (*Date, *Amount, Payee, Description, Reference)
python3 qbo_validator.py statement_xero.csv
```

## What It Checks

1. **QuickBooks `.qbo` (OFX SGML 102):**
   - Presence of `OFXHEADER:100` and `<INTU.BID>` (QuickBooks rejects generic `.ofx` files missing `<INTU.BID>`).
   - Valid `YYYYMMDD` `<DTPOSTED>` timestamps and signed `<TRNAMT>` decimals.
   - Unique `<FITID>` per transaction so QuickBooks doesn't silently skip rows as duplicates.
   - Optional mathematical reconciliation (`Opening Balance + Sum(TRNAMT) == Closing Balance` within `±$0.02`).
2. **Xero Official Bank Statement CSV:**
   - Exact required headers (`*Date`, `*Amount`).
   - Clean numeric amounts with zero blank dates.

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
