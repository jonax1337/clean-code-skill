The export works again: `npm run export` finishes and writes all 8 invoices, including INV-1041 (Birch & Co, 120.00). All 13 tests pass, and the two new ones failed before the fix.

**Cause:** customers come from two files, billing and the CRM. The CRM file calls the id `customer_id`, but the code looks for `customerId`, so no CRM customer was ever found. INV-1043 (Lindqvist AB) and INV-1045 (Tulpen BV) would have crashed too.

**What changed**
- `src/sources.js`: CRM customers now get the `customerId` field when they are loaded, so everything that uses them can find them.
- `src/export.js`: if a customer really doesn't exist, the export now stops with a clear message, such as `Unknown customer "C-9" (referenced by invoice INV-2)`. It writes no rows, as the README requires.
- `tests/cli.test.js`: this new file runs the real command for both cases.
- `README.md`: it now mentions the different id name.

**Before you send the file**
- **Create it from Git Bash or cmd:** run `npm run export > invoices.csv` there. In older Windows PowerShell (5.1), `>` saves as UTF-16 and can garble names like "Holm & Sønner".
- **Check the period:** the invoices in `data/` are all from October 2026. If accounting expects a later month, update the data files first.

**Same id in both files:** the CRM entry would now silently win over the billing one. No ids overlap today, so I left that alone, but you may want to decide which system should take priority.

I haven't committed anything.