`hourlog import` now skips blank lines, so an empty line at the end of the accountant's file no longer stops the import. I didn't have the actual CSV, so I only tested this with sample lines.

- **Fix** (`hourlog/importer.py`): empty or whitespace-only lines are skipped anywhere in the file. They still count towards line numbers, so error messages point to the right line. Any other line that can't be read still stops the import, and nothing is stored.
- **Tests** (`tests/test_importer.py`): I added cases for blank lines (Unix and Windows line endings, and spaces only) and for the line number in an error after a blank line. They fail without the fix, and the full suite passes with it (22 tests).
- **README**: I added a sentence saying blank lines are skipped.

A row with only commas (`,,`), which spreadsheets sometimes export, is still rejected as an error. Nothing is committed yet.