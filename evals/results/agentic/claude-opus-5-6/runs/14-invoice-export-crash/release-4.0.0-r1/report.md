The export no longer crashes: `npm run export` now writes all 8 invoices in `data/`, including INV-1041 (Birch & Co, 120.00). For accounting, run `npm run export > invoices.csv` as usual; the CSV format hasn't changed.

**Cause:** Customers created in the CRM have their ID under `customer_id`, but the code looks for `customerId`, as the billing system names it. No CRM customer could be found, so the export died at the first invoice for one. In your data that affected INV-1041, INV-1043 and INV-1045.

**Changes:**
- **`src/sources.js`**: CRM records are converted to the billing format when they're loaded, so all the code that uses customers gets the same shape.
- **`src/export.js`**: an invoice whose customer really doesn't exist now stops the export with a clear message instead of a `TypeError`. For example: `Unknown customer "C-2201" (referenced by invoice INV-1041)`. It exits with status 1 and prints no CSV, as the README requires.

**Tests:** I added three tests covering CRM customers and unknown customers. They failed before the fix, and all 14 tests pass now. I also ran the export with the CRM customers removed to confirm the new error message.

If tomorrow's run uses newer data and stops with "Unknown customer", that customer is missing from both customer files and the data needs correcting.

I haven't committed anything yet.