`mergeContacts` is now fast. With synthetic data at your sizes (50k in the book, 30k uploaded, half of them matches), it went from **169 s to 156 ms**. Both versions produced 65,000 contacts.

**Cause:** every uploaded row scanned the whole address book, re-normalizing both emails at each step, which adds up to over a billion comparisons. The function in `src/import.ts` now builds a `Map` from email to position once, then does a single lookup per row.

**Behavior is meant to be unchanged.** Order, case and whitespace-insensitive matching, and duplicates within one upload work as before. If the stored book already has the same email twice, the first entry still gets the merge. I added a test for that and ran it against the old code first.

All 9 tests and the type check pass. The timing covers `mergeContacts` only, not CSV parsing or writing.

**Something you might want to check:** contacts with a blank email all count as the same person. An uploaded row with no email is merged into the first stored contact that has none, even if it's someone else, and its name and phone overwrite theirs. The old code did this too, so I didn't change it. If your CSVs can contain blank emails, I'd suggest always appending those rows instead.