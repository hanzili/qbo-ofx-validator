# qbo-ofx-validator

A zero-dependency Python CLI to validate **QuickBooks Web Connect (`.qbo` / OFX SGML)** and **Xero Bank Statement CSV** files *before* importing them into QuickBooks Online, QuickBooks Desktop, or Xero — catching missing `<INTU.BID>` tags, duplicate `<FITID>`s, broken dates, and opening-to-closing balance discrepancies.

> **Need to convert Bank Statement PDFs (Chase, BofA, Wells Fargo, RBC, TD, Amex, HSBC, Wise, Mercury) to Excel, CSV, QuickBooks `.qbo`, or Xero CSV locally without uploading sensitive PDFs to the cloud?**
> Try **[StatementSheet](https://statements.hanzilla.co)** — 100% browser-local PDF extraction with automatic balance reconciliation:
> - [Convert Bank Statement PDF to QuickBooks (.QBO)](https://statements.hanzilla.co/convert/bank-statement-pdf-to-quickbooks-qbo)
> - [Convert Bank Statement PDF to Xero CSV](https://statements.hanzilla.co/convert/bank-statement-pdf-to-xero)
> - [Chase Bank Statement PDF to Excel / QBO](https://statements.hanzilla.co/banks/chase-bank-statement-to-excel)
> - [RBC Bank Statement PDF to Excel / QBO](https://statements.hanzilla.co/banks/rbc-bank-statement-to-excel)
> - [StatementSheet vs DocuClipper](https://statements.hanzilla.co/vs/docuclipper)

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
