The export works again: `npm run export` now finishes and writes all 8 invoices, including INV-1041 (Birch & Co, 120.00).

**Cause:** the CRM export calls the ID field `customer_id`, while the billing export and the code use `customerId`. No CRM customer could be found, so the export crashed at the first invoice belonging to one.

**Fix:**
- `src/sources.js`: CRM records are renamed to `customerId` as they're loaded. The data files and CSV format are unchanged.
- `src/export.js`: a customer that really doesn't exist now gives `Unknown customer "…" (referenced by invoice …)` instead of the `TypeError`. As the README requires, nothing is skipped and no file is produced.

I added tests for both, including one that exports the files in `data/`, and all 14 tests pass.

To create the file for accounting:

```
npm run export > invoices.csv
```

The names include non-ASCII characters (`Holm & Sønner`), and Windows PowerShell 5 can garble these when redirecting with `>`. Running `cmd /c "node src/cli.js data > invoices.csv"` avoids that.

I haven't committed the changes.