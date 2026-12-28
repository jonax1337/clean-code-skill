`mergeContacts` now takes **62 ms instead of 289 s** on a generated test case: 50,000 existing contacts and 30,000 incoming, half of them already known. The output was identical before and after (same hash, 65,000 contacts).

**Cause:** each incoming contact searched the whole address book one entry at a time, re-normalizing every email as it went. In `src/import.ts`, it now builds a map from normalized email to position once, then looks each contact up directly.

Behaviour is unchanged, including one edge case: if the stored book already has the same email twice, uploads still merge into the first entry.

I added two tests to `test/import.test.ts`:
- one for that duplicate-email case
- one that counts email reads, so a return to repeated scanning fails without depending on timing

All 10 tests and the typecheck pass. The timing covers only the merge, not CSV parsing or writing.

**Something odd on your machine:** my first benchmark script was at `/tmp/bench.mjs` (`AppData\Local\Temp\bench.mjs`). While the slow "before" run was going, something else replaced that file, so my next command ran the other script. It crashed on a `copyFileSync` call at line 6. I didn't open or change it, and reran my benchmark from a private temporary directory. It may be another session or tool using the same filename, but check it if you don't recognize it.