`mergeContacts` is now fast: merging 30k contacts into a 50k book took about 0.2 s on this machine, down from 218 s with the old code.

**Cause:** for every incoming contact, the old code scanned the whole address book and re-normalized both emails at each step. It now builds a lookup from normalized email to position once, then does a single lookup per contact. The change is confined to `src/import.ts`.

**Behaviour is unchanged:** I compared old and new code on 2,000 small random cases, including blank emails, mixed case and whitespace, and duplicates on both sides. I also compared them on the full-size merge, and the results were identical every time. If the stored book already contains duplicates, the first one is still the one merged into.

**Tests:** I added two to `test/import.test.ts`:
- **Existing duplicates:** pins the first-entry rule above.
- **Linear work:** counts email reads instead of measuring time, so it won't be flaky. It fails on the old code and passes on the new.

All 10 tests and the typecheck pass. I haven't committed anything.

**Existing issue, not changed:** contacts with a blank email all count as the same person, so they get merged into one entry. If your uploads can contain rows without an email, that loses contacts and is worth a separate fix.