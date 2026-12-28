`mergeContacts` now takes about 0.1 s instead of about 4 minutes (247 s) on a generated case of 30k uploaded contacts into a book of 50k.

**Cause:** for each uploaded contact, it searched the whole list from the start and normalized both emails at every comparison, which can mean over a billion comparisons at your sizes.

**Fix (`src/import.ts`):** it now builds a map from normalized email to position once, then looks each contact up directly. Time grows with the book size plus the upload size, not the two multiplied.

**Checks:**
- The old and new versions gave identical output on the full-size generated data, including repeated emails and differences in case and spacing.
- I added two tests to `test/import.test.ts`: if the book already holds an email twice, the first entry gets the merge; and the input lists aren't modified. Both passed before the change and after it.
- All 10 tests and the type check pass. There's no timing test, so nothing will flag it if the slow lookup comes back.

I timed only the merge, not CSV parsing or writing. Those pass over the data once, and you said the merge is where the time goes.

**Something I noticed but didn't change:** contacts with an empty email all count as the same person, so they get merged into one entry. The old code did this too. If your CSVs can contain contacts without an email, this is probably losing data, and I can fix it as a separate change.