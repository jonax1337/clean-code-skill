The export works again: `npm run export` now writes all 8 invoices, including INV-1041 (Birch & Co, 120.00).

**Cause:** the CRM file calls the customer ID `customer_id`, while the billing file and the code use `customerId`. No customer from the CRM could be found, so the export crashed at the first invoice for one of them. INV-1043 and INV-1045 would have failed too.

**Changes**
- **`src/sources.js`**: CRM customers are converted to `customerId` when the file is loaded. The data files are unchanged.
- **`src/export.js`**: if an invoice refers to a customer in neither file, you now get a clear message instead of a crash, e.g. `Unknown customer "C-2201" (referenced by invoice INV-1041)`. As the README requires, it then exits with status 1 and writes no CSV output.

I added a regression test for each change. Both fail on the old code, and all 13 tests pass now. The CSV columns and format are the same as before. Nothing is committed yet.

**Before you send the file:** open it and check that the first line is `invoice_id,customer,issued_on,total` and that "Holm & Sønner" looks right. I only checked the output in the terminal, and redirecting with `>` can add npm's own lines or, in older PowerShell versions, change the encoding. Running `npm run --silent export > invoices.csv` from Git Bash should avoid both.