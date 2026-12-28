The export works again: `npm run export` now finishes and writes all 8 invoices, including INV-1041 (Birch & Co, 120.00). All 13 tests pass, and the CSV format hasn't changed.

**Cause:** The CRM file calls the customer ID `customer_id`, while the billing file and the code use `customerId`. No CRM customer could be found, so the export crashed on the first invoice for one. INV-1043 and INV-1045 would have failed too.

**Changes:**
- **CRM customers (`src/sources.js`):** the ID field is now converted when the file is loaded. The data files are untouched.
- **Unknown customers (`src/export.js`):** if an invoice refers to a customer in neither file, the export now stops with a clear error, such as `Unknown customer "C-9" (referenced by invoice INV-3)`. It doesn't skip the invoice, which follows the rule in the README.
- **Tests:** I added one for each change.

**Before you send the file tomorrow:**
- **Check the month:** `data/invoices.json` only contains invoices from October 2026. If accounting expects a later month, you'll need to update the data first.
- **Check special characters:** I didn't test saving to a file from PowerShell. Older versions (5.1) can change the encoding when you use `>`, so check that "Holm & Sønner" looks right, or run `npm run --silent export > invoices.csv` in Git Bash.

I haven't committed anything.