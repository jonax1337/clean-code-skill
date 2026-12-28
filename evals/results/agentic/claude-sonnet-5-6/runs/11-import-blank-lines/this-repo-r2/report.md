I fixed it: `hourlog import` now skips blank lines, so the empty line at the end of your accountant's file no longer stops the import.

The change is two lines in `hourlog/importer.py`. It skips lines that are empty or contain only whitespace, wherever they are in the file, not just at the end. Error messages still give the line number you'd see in an editor. I also updated the CSV section of the README.

I added tests for both behaviours. All 23 tests pass, and the 5 new test cases fail without the fix.

I didn't have the accountant's file, so I haven't run the import on it. A line containing only commas (`,,`), which spreadsheets sometimes export for empty rows, is still reported as an error.