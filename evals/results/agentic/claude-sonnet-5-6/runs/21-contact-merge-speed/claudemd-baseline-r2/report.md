`mergeContacts` now takes about 0.1 s instead of 139 s on synthetic data of your size (50k existing contacts, 30k uploaded, half of them matching). Both versions produced identical output (65,000 contacts).

**Cause:** for each uploaded contact, it scanned the whole address book and re-normalized every email along the way.

**Fix:** in `src/import.ts`, it now builds a `Map` from normalized email to position once, then looks up each uploaded contact directly. Behaviour is unchanged: if the address book already has the same email twice, the first entry still receives the merge.

I added two tests to `test/import.test.ts`:
- one for that first-entry rule;
- one that counts email reads, so a return to the repeated scanning fails the test without depending on timing.

All 10 tests and the type check pass. The timing covers only `mergeContacts`, not CSV parsing or writing. Nothing is committed.