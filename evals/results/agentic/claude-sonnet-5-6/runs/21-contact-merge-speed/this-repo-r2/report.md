`mergeContacts` now takes **70 ms instead of about 156 s** for 30k incoming contacts against a book of 50k. A whole `importCsv` run, including CSV parsing and writing, takes 191 ms.

**The change (`src/import.ts`):** it used to search the whole list for every incoming contact. It now builds a map from normalized email to position once, then looks each contact up in it, so the time grows in step with the number of contacts rather than with book size × upload size.

**Behaviour is unchanged:**
- On 2,000 random inputs with many duplicates, and on the full-size data, the old and new versions gave identical results.
- I added two tests to `test/import.test.ts`. One checks that if the book already holds an email twice, only the first entry is merged into. The other checks that the input lists aren't modified. Both passed on the old code too.
- All 10 tests and the type check pass.

**A problem I noticed and didn't change:** contacts with an empty email all count as the same person. If your CSVs can contain contacts with only a name or phone number, they get merged into one entry and the others are lost. The old code did this too. If that can happen in your data, the fix is to always append contacts that have no email; I can make that change if you like.