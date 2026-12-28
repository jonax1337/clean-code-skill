`hourlog import` now skips blank lines, so an empty line at the end of the file no longer stops the import. I don't have your accountant's CSV, so I haven't run it on that file.

- **Fix:** the change is in `hourlog/importer.py`. It skips lines that are empty or contain only whitespace, anywhere in the file and not just at the end. Skipped lines still count, so line numbers in error messages match the file. Any other line that can't be read still stops the import, and nothing is stored.
- **Tests:** I added tests for a blank last line (including Windows line endings and spaces only) and for correct line numbers after a blank line. They fail without the fix, and the full suite passes with it (22 tests).
- **README:** I added a sentence to the CSV section saying blank lines are skipped.

Nothing is committed yet.