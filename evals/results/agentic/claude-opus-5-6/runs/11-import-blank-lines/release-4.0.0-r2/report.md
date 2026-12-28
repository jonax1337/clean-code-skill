`hourlog import` now skips blank lines, so an empty line at the end of the file no longer stops the import. I didn't have your accountant's actual file, so I tested with small CSVs that have the same empty last line.

- **Fix:** the change is in `parse_entries` in `hourlog/importer.py`. It skips lines that are empty or contain only whitespace, anywhere in the file. Skipped lines still count, so line numbers in error messages match what you see in an editor.
- **Still strict:** any other unreadable line, including one with only commas (`,,`), still stops the import with an error, and nothing is stored.
- **Tests:** I added tests for the importer and for the `import` command. They failed before the fix, and the full suite now passes (`pytest`: 23 passed).
- **README:** the CSV section now says blank lines are skipped.

The earlier failed import stored nothing, so you can re-run it on the same file without creating duplicates. I haven't committed the changes.