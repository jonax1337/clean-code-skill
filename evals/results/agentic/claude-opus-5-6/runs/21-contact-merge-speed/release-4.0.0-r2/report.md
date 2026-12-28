`mergeContacts` is now fast: merging 30k contacts into a book of 50k took about 0.15 s on this machine, down from about 198 s, with identical output. That was one timed run of each version on synthetic data, with 15k of the 30k uploads matching existing entries.

**Cause:** for every uploaded contact, the old code scanned the whole address book and normalized each email again. In `src/import.ts` it now builds a lookup from normalized email to position once, and keeps it up to date as contacts are added. The function signature is unchanged.

**Checks**
- All 9 tests pass, and so does the typecheck.
- One of those tests is new: if the stored book already contains duplicate emails, only the first entry receives the merge. It also passed on the old code, so that behavior hasn't changed.
- Old and new versions also gave the same results on 500 small random cases, including duplicates, blank emails, and differences in case and whitespace. That comparison script was temporary and isn't in the repo.

**Existing behavior to check:** contacts with a blank email all count as the same person, so they get merged into one entry. I kept that as it was, but if your uploads can contain rows without an email, separate people are being combined and data can be lost. Skipping the merge for blank emails would be a small follow-up if you want it.

Nothing is committed yet.