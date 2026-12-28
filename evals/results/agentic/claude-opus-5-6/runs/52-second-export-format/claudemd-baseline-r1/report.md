`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, ready for a plain `COPY accessions FROM STDIN`. I couldn't test an actual load because there's no Postgres on this machine, so have the reporting team try one file first.

All 20 tests pass, 7 of them new. The CSV export of `data/catalogue.txt` is byte-identical to before, with CSV still the default.

**What the output looks like**
- It's UTF-8 with no header line and no byte order mark.
- Dates are written like `2023-07-14` and decimals like `87.5`.
- Text is exactly as in the catalogue, without the CSV's apostrophes or flattened notes. Line breaks, tabs and backslashes are escaped so they load back intact.
- Fields that haven't been recorded become NULL, while text left blank on purpose becomes an empty string. The review queue and collecting plan therefore work as `docs/warehouse.md` describes: SB-0097 (`notes =`) drops out of the queue and SB-0110 (no notes) stays in it.

**How it behaves**
- `--format` works together with `--status` and `--out`. An unknown or missing format is a usage error with exit code 2, like the other options.
- Withdrawn accessions are still left out.

The new code is in `PgCopyWriter.java`, with the option added in `ExportCommand.java`. I also updated the usage text and the README. In `docs/warehouse.md`, loading commands replace the note about reworking the CSV by hand. Nothing is committed yet.