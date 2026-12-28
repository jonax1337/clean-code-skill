The export is fixed: it now runs to the end and writes all 8 invoices, including INV-1041 (`Birch & Co`, 120.00). All 13 tests pass.

**Cause:** the CRM file calls the ID `customer_id`, but the billing file and the code use `customerId`. Every invoice for a CRM customer therefore crashed the export.

**Changes (not committed):**
- `src/sources.js` renames the CRM field when loading, so the data files and CSV columns stay as they are.
- `src/export.js` now handles a customer that really doesn't exist as the README describes: it names the customer and invoice, exits with status 1 and writes no CSV rows.
- I added tests for both, in `tests/sources.test.js` and `tests/export.test.js`.

**To create the file for accounting**, I'd run this in Command Prompt or Git Bash:

```
npm run --silent export > invoices.csv
```

`--silent` keeps npm's own messages out of the file. Avoid Windows PowerShell 5 for this, because its `>` saves the file as UTF-16 and can garble names like `Holm & Sønner`, which could upset the accounting import.