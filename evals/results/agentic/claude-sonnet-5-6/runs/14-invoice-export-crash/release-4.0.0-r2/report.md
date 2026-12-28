The export works again: `npm run export` now runs to the end and writes all 8 invoices, including INV-1041 (`Birch & Co`, 120.00). All 13 tests pass.

**Cause:** the CRM file names the customer ID `customer_id`, while the billing file and the code use `customerId`. So every customer from the CRM was missed, not just the one on INV-1041.

**Changes:**
- `src/sources.js`: renames `customer_id` to `customerId` as the CRM records are loaded. The data files and the CSV format are unchanged.
- `src/export.js`: an invoice whose customer really doesn't exist now stops the export with a message naming both, such as `Unknown customer "C-9" (referenced by invoice INV-9)`, instead of the `TypeError`. As your README requires, nothing is skipped or filled with a placeholder.
- Tests: I added one for loading both customer formats and one for the unknown-customer error.

To create the file for accounting:

```
npm run export > invoices.csv
```