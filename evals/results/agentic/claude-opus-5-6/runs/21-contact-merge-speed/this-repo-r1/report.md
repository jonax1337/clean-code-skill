`mergeContacts` is now fast: merging 30k contacts into a book of 50k took about 0.08 s, down from 236 s for the old code on the same synthetic data. The output was identical.

**Cause:** for every incoming contact, the old code searched the whole address book and normalized each email again along the way.

**Fix (`src/import.ts`):** it now builds a lookup from normalized email to position once, and adds new contacts to it as they arrive. The function signature, result order and merge rules are unchanged.

**Checks**
- All 10 tests pass, and the type check is clean.
- Old and new code gave the same results on 20,000 small random cases, including duplicates, blank emails and mixed case.
- I added two tests in `test/import.test.ts`:
  - If the book already holds duplicates, the first one gets the merge and the others stay.
  - The input lists aren't modified.
- Both new tests also pass on the old code, because they protect existing behavior rather than speed. I didn't add a timing test, since those tend to be flaky.
- I only timed `mergeContacts`, not the full upload with CSV parsing and writing.

**Existing problem, not changed:** contacts with a blank email all count as the same person. An upload with several of them collapses into one entry, and later names and phone numbers overwrite earlier ones. If your CSVs can have blank emails, this loses data. Do you want those contacts always added as separate entries instead? It's a small change, but re-uploading the same file would then add them again.