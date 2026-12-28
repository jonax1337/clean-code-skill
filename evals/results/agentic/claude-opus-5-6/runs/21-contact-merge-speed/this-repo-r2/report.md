`mergeContacts` now merges 30k contacts into a book of 50k in about 0.1 s, with the same results as before.

**Cause:** for every uploaded contact, it searched the whole address book and normalized the emails again on each comparison. That is up to roughly 2 billion comparisons at your sizes.

**Fix (`src/import.ts`):** it now builds a lookup from normalized email to position once, then does one lookup per uploaded contact. Time grows with the size of the two lists added together, not multiplied.

| Book / upload | Before | After |
|---|---|---|
| 5k / 3k | 1,376 ms | 8 ms |
| 50k / 30k | not run (you reported minutes) | 102 ms |

These timings use synthetic contacts, with half the upload matching existing entries, and cover only `mergeContacts`, not CSV parsing.

**Checks**
- All 10 tests and the type check pass.
- Old and new code gave identical output on 20,000 small random cases, including duplicates, blank emails and non-ASCII addresses.
- I added two tests, and both also pass on the old code:
  - If the book already contains duplicates, the first entry gets the merge. This test fails if I deliberately break that rule.
  - The input lists are not modified.

**Existing problem, left unchanged:** contacts with a blank email all count as the same person, so they get merged into one entry and their names and phone numbers overwrite each other. If your uploads can contain blank emails, this loses data. Should those contacts be added as separate entries instead?