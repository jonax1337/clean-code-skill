Blank-line fix is in and all 23 tests pass; writing up the report now.

`hourlog import` now skips empty and whitespace-only lines, so the blank line at the end of your accountant's file should no longer stop it.

- **Fix:** two lines in `hourlog/importer.py`. Blank lines are skipped wherever they appear, and error messages still give the line number as it is in the file.
- **Tests:** I added tests for skipping blank lines and for the line numbering to `tests/test_importer.py`. The full suite passed after my last edit (23 tests).
- **README:** the CSV import section now says blank lines are ignored.

I didn't have the accountant's file, so I haven't run the import on it. Nothing is committed.