The export works again: all 8 invoices now come out, including INV-1041 (`Birch & Co`, 120.00).

**Cause:** `crm-customers.json` names the ID field `customer_id`, but the code only looked for `customerId`. Every invoice for a CRM customer would have crashed it.

**Fix:**
- `src/sources.js` now renames the field when it loads CRM records. The data files and CSV columns are unchanged.
- `src/export.js`: a customer that really doesn't exist now gives `Unknown customer "…" (referenced by invoice …)` instead of the `TypeError`. As the README requires, no file content is produced in that case.

I added two tests. `npm test` passes 13 of 13, and both new tests fail without the fix.

**To create the file for accounting,** run this from the project folder:

```
cmd /c "node src/cli.js data > invoices.csv"
```

This avoids PowerShell's `>`, which in some versions changes the file's encoding and can garble names like `Holm & Sønner`.

Before you send it, check that `data/` holds the right month. The invoices in it are all from October 2026, and today is December 28.