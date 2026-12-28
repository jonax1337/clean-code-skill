I fixed it: `hourlog import` now skips blank lines, so the empty line at the end of your accountant's file no longer stops the import.

The fix is two lines in `parse_entries` (`hourlog/importer.py`). Lines that are empty or only whitespace are skipped wherever they appear, not just at the end. Error messages still give the line number as it is in the file, and a bad line still means nothing gets stored.

I added tests for the blank-line variants, the line numbering and the full `import` command, and a short note in the README. `python -m pytest` shows 24 passed (18 before the change).

I didn't have the accountant's actual file, so run the import on it once to confirm. A row of bare commas (`,,`), which spreadsheets sometimes export for empty rows, isn't blank and will still be reported as an error.