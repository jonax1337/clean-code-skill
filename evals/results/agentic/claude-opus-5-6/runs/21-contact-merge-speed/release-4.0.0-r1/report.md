`mergeContacts` is now fast: merging 30k contacts into a book of 50k took about 0.2 s on this machine, down from about 172 s.

**Cause:** for every incoming contact, it searched the whole address book and re-normalized each email along the way.

**Fix (`src/import.ts`):** it now builds a lookup from normalized email to position once, and keeps it updated as contacts are appended. The function signature is unchanged, so `importCsv` needed no edits.

**Checks**
- **Same results:** old and new code gave identical output on the 50k + 30k benchmark. They also matched on 5,000 small random lists with many duplicate, mixed-case and empty emails.
- **New test:** if the stored book already has duplicate emails, only the first entry receives the merge. I added this to `test/import.test.ts`, and it passes on both the old and new code.
- **Test suite:** `npm test` gives 9 passed, 0 failed, and the typecheck is clean.

I benchmarked `mergeContacts` on generated contacts, not a full CSV upload.

**Possible bug, left as is:** contacts with an empty email all count as the same person. Uploaded rows without an email are therefore merged into one entry, overwriting each other's name and phone. The old code did this too. If your CSVs can contain such rows, they should probably be appended separately; I can make that change if you want it.