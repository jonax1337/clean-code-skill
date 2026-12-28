The export works again. `npm run export` now writes all 8 invoices in `data/`, including INV-1041 (Birch & Co, 120.00), and exits with status 0.

**Cause:** the crash hit every customer that came from the CRM. The CRM file calls the ID field `customer_id`, while the billing file and the code use `customerId`. CRM customers were therefore never found by ID. In your data that affected INV-1041, INV-1043 and INV-1045.

**Changes**
- **`src/sources.js`**: CRM records are converted to `customerId` when they are loaded, so the rest of the code sees one format. The data files are untouched.
- **`src/export.js`**: the export now looks customers up with the existing `requireCustomer`. If a customer is missing from both systems, you get `Unknown customer "C-9" (referenced by invoice INV-2)`, exit status 1 and no CSV output, as the README requires.
- **`tests/cli.test.js`** (new): runs the real export with customers from both systems, and with an unknown customer. Both tests failed before the fix.

`npm test` now gives 13 passed, 0 failed. The CSV columns and format are unchanged, and nothing is committed yet.

**Before you send the file:** the invoices in `data/` are all from October 2026. If accounting expects a later month, put the current exports in `data/` first, then run `npm run export > invoices.csv`. Check that "Holm & Sønner" displays correctly in the file, because some PowerShell versions change the encoding when you redirect with `>`. If it looks wrong, run the same command from Git Bash.