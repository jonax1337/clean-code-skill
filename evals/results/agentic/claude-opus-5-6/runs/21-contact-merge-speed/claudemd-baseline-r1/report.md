`mergeContacts` is now fast: merging 30k contacts into a book of 50k takes about 65 ms on this machine. The old code took about 3 s for just 600 incoming contacts against the same book, which extrapolates to a few minutes for the full 30k.

**Cause:** for every incoming contact, it scanned the whole address book and re-normalized every email along the way.

**Fix (`src/import.ts`):** it now builds a lookup from normalized email to position once and keeps it updated as contacts are added. The merge rules and output order haven't changed.

**Tests added (`test/import.test.ts`):**
- **Speed:** this counts email reads instead of timing them, so it won't be flaky. It fails on the old code and passes on the new.
- **Existing duplicates:** if the book already holds two entries with the same email, the first one still gets the merge.

**Checks:**
- All 10 tests and the typecheck pass.
- Old and new versions gave identical results on 2,000 small random cases, including duplicates, blank emails and mixed case or whitespace.
- I timed `mergeContacts` on its own with generated data, not a full CSV upload.

**Possible data problem:** contacts with a blank email all count as the same person, so they get merged into one entry. The old code did this too, so I left it alone. If your uploads can contain rows without an email, that loses data and is worth a separate fix.