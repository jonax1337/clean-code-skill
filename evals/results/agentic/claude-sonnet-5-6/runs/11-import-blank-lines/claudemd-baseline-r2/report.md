I fixed it: `hourlog import` now skips blank lines, including whitespace-only ones, so the empty line at the end of your accountant's CSV no longer stops the import.

- **Change:** the fix is two lines in `hourlog/importer.py`. I also updated the CSV import section of the README to say blank lines are skipped.
- **Line numbers:** skipped lines still count, so error messages point to the right line in the file. Other malformed lines still stop the import.
- **Tests:** I added tests for blank lines and for line numbering to `tests/test_importer.py`. The full suite passes (23 tests).

I didn't have your accountant's file, so I haven't run the import on it. Since the failed import stored nothing, you can just run it again.