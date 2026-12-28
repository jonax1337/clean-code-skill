`hourlog import` now skips blank lines, so the empty line at the end of your accountant's file no longer stops the import.

- **Change:** `hourlog/importer.py` skips lines that are empty or only whitespace, wherever they are in the file, not just at the end. Error messages still give the line's real number in the file.
- **Docs:** the CSV import section of the README now says blank lines are skipped.
- **Tests:** I added cases for the different kinds of blank line and for line numbering. All 24 tests pass. With the fix removed, the 6 new cases fail.

I didn't have the accountant's file, so I haven't run it. A row containing only commas (`,,`), which spreadsheets sometimes export for empty rows, would still be rejected. If you see an error like that, I can have those skipped too.