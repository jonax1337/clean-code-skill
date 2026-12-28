The export runs again: all 8 invoices are in the output, including INV-1041 (Birch & Co, 120.00). You can create the accounting file with `npm run export > invoices.csv`.

**Cause:** the CRM file calls the customer ID `customer_id`, while the billing file and the rest of the code use `customerId`. No customer from the CRM could be found, so the export crashed at the first invoice for one. INV-1043 and INV-1045 would have failed too.

**Changes**
- **`src/sources.js`**: CRM records now get the `customerId` name when they are loaded. The data files and CSV format are unchanged.
- **`src/export.js`**: the export now uses the existing `requireCustomer` check, as the README describes. If a customer really doesn't exist, you get `error: Unknown customer "C-9" (referenced by invoice INV-2)`, exit status 1 and no rows, instead of a crash.
- **`tests/cli.test.js`** (new): covers an export with customers from both systems, and one with an unknown customer. Both tests failed before the fix, and all 13 tests pass now.

**Before you send it**
- **Check the month:** the invoices in `data/` are all from October 2026. If accounting expects a later month, `invoices.json` needs refreshing first.
- **Duplicate customer IDs:** if an ID ever appears in both systems, the CRM name now wins without a warning. There are no such duplicates in the current data, so I left that alone.

Nothing is committed yet.