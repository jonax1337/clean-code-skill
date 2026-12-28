The export works again: `npm run export` now produces all 8 invoices, including INV-1041 (`Birch & Co`, 120.00).

**Cause:** the CRM file calls the ID `customer_id`, while the billing file and the code use `customerId`. Every invoice for a CRM customer therefore failed to find its customer.

**Fix:**
- `src/sources.js` renames the field as the CRM file is loaded, so the data files stay as delivered. This also covers the customer statement, which uses the same customer list.
- `src/export.js`: if an invoice refers to a customer that really doesn't exist, you now get `error: Unknown customer "…" (referenced by invoice …)` and no CSV, as the README describes. No invoice is skipped or given a placeholder name.

I added two tests, one for each change. Both fail without the fix, and all 13 tests pass with it.

**To create the file for accounting:**

```
npm run export > invoices.csv
```

If you run this in Windows PowerShell 5.1, `>` saves the file as UTF-16 and can garble names like `Holm & Sønner`. Running it from `cmd` or Git Bash avoids that. Open the file and check that name before you send it.