I fixed it: `hourlog import` now skips blank lines, including lines that contain only spaces, so the empty line at the end of your accountant's file no longer stops the import.

- **Fix:** two lines in `hourlog/importer.py`. Blank lines are skipped anywhere in the file, not only at the end. They still count towards line numbers, so error messages point to the right line.
- **Other bad lines:** they still stop the import with nothing stored.
- **Tests and docs:** I added tests for both behaviors in `tests/test_importer.py` and a sentence in the README. The new tests failed with your error before the fix, and `python -m pytest` now shows 22 passed.

I didn't have the accountant's file, so try the import on it once. The failed attempt stored nothing, so running it again won't create duplicates from that attempt. Nothing is committed yet.