The import is fast now. On synthetic data (50k in the book, 30k uploaded, half of them already present), the whole `importCsv` took **about 0.2 s**, including CSV parsing and writing. The old `mergeContacts` alone took **about 158 s** on the same contacts.

**Cause:** for each uploaded contact, `mergeContacts` searched the whole address book and normalized both emails again at every step. That adds up to billions of comparisons at your sizes.

**Fix** (`src/import.ts`): it now builds a `Map` from normalized email to position once, then looks each uploaded contact up directly. Newly appended contacts are added to the map, so duplicates within one upload still merge.

**Behavior is unchanged:**
- If the book already holds the same email twice, uploads still merge into the first entry only. I added a test for this and ran it against the old code before changing it.
- On 500 random cases with duplicates and mixed case or whitespace in emails, the old and new functions gave identical results.
- `npm test` passes (9 of 9), and `npm run typecheck` reports no errors.