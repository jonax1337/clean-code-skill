`hourlog import` now skips blank lines, so the empty line 41 in your accountant's file no longer stops the import. I don't have that file, so I tested with a small CSV that ends in an empty line.

- **What counts as blank:** empty lines and lines with only spaces, anywhere in the file, not just at the end.
- **Errors:** any other unreadable line still stops the import and nothing is stored. Skipped lines still count, so the line number in an error matches the file.

The fix is in `parse_entries` in `hourlog/importer.py`, and I added a sentence about blank lines to the README. The new tests failed before the fix, and the full suite now passes (`pytest`: 24 passed). Nothing is committed yet.

A line of only separators (`,,`), which some spreadsheet exports add at the end, still gives an error. I left that alone because it isn't what you're seeing here.