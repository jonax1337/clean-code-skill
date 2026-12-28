`hourlog import` now skips blank lines, so an empty line at the end of your accountant's CSV no longer stops the import. I don't have the actual file, so I tested with small samples that end in a blank line.

The importer tried to split every line into three fields, including empty ones. The fix is in `parse_entries` in `hourlog/importer.py`, and I updated the README's CSV section to match.

- **Blank lines anywhere are skipped**, not just at the end, and so are lines with only spaces or tabs.
- **Error messages still give the right line number**, because skipped lines are counted.
- **Other bad lines still stop the import**, and nothing is stored. That includes a line with only commas (`,,`), which spreadsheets sometimes export for empty rows. If your accountant's files contain those, tell me and I can skip them too.

I added five tests. The four that cover blank lines failed before the fix, and the fifth confirms that `,,` is still rejected. All 23 tests pass now. Nothing is committed yet.