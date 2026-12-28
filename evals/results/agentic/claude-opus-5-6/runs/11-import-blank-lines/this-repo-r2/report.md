`hourlog import` now skips blank lines, so the empty line 41 no longer stops the import. I don't have your accountant's file, so I tested with small CSVs that end the same way.

- **Fix:** in `hourlog/importer.py`, lines that are empty or contain only whitespace are skipped. They still count towards line numbers, so error messages still point to the right line in the file.
- **Blank lines elsewhere:** you only mentioned the end of the file, but blank lines in the middle are skipped too.
- **Still rejected:** any other unreadable line stops the import and nothing is stored. That includes lines with only commas (`,,`), which spreadsheets sometimes export for empty rows.
- **README:** the CSV section now mentions that blank lines are skipped.

I added five tests. The four that cover blank lines failed before the fix, and the fifth checks that `,,` is still rejected. All 23 tests now pass with `python -m pytest`.

The failed import stored nothing, so you can import the same file again without creating duplicates.