The export works again: `npm run export` now exits 0 and produces all 8 invoices (INV-1038 to INV-1045), including INV-1041 for Birch & Co.

**Cause:** the CRM's customer file calls the ID `customer_id`, while the code expects `customerId`. Every customer from the CRM was therefore "not found", and the export crashed on the first of their invoices.

**Fix:**
- `src/sources.js` now renames the field as CRM records are loaded. The data files are unchanged, so new CRM exports will work as delivered.
- `src/export.js`: if an invoice ever refers to a customer that really doesn't exist, you now get `Unknown customer "…" (referenced by invoice …)` instead of the `TypeError`. It still produces no file rather than skipping the invoice, as the README requires.

I added a test for each change. Both failed before the fix, and all 13 tests pass now. Nothing is committed.

**To create the file for accounting**, run this from Git Bash or `cmd`:

```
npm run --silent export > invoices.csv
```

`--silent` keeps npm's own messages out of the file. I'd avoid redirecting with `>` in Windows PowerShell 5.1, which saves the file as UTF-16 and can garble characters such as the "ø" in "Holm & Sønner".