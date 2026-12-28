`export --format pgcopy` now writes the accessions in Postgres' text format, with the same accessions and columns as the CSV. I couldn't load the output into a real Postgres because none was running here, so have the reporting team try one load first. All 20 tests pass, 7 of them new.

**What the reporting team gets**
- **Layout:** one tab-separated line per accession, in the table's column order, with no header or byte order mark. A plain `COPY accessions FROM STDIN` would read a header as data.
- **Unrecorded or blank:** a field that was never recorded becomes `NULL`, while a text field left blank on purpose becomes an empty string. Reviewed accessions with blank notes therefore stay out of the review queue.
- **Values:** dates look like `2023-07-14` and decimals like `87.5`. Notes keep their line breaks, tabs and backslashes, and don't get the apostrophe the CSV puts before formula-like text.

**CSV:** it is still the default. For `data/catalogue.txt`, the output is byte-for-byte the same as before the change.

`--format` works together with `--status` and `--out`. An unknown or missing format value gives the usual usage error with exit code 2.

**When loading**
- The output is UTF-8, so the database client encoding must be UTF-8 too.
- On Windows, use `--out FILE` rather than redirecting with `>`, because some PowerShell versions re-encode redirected output.

The new code is in `PgCopyWriter.java`. I also updated the usage text, the README and `docs/warehouse.md`, where the new loading instructions replace the note about reworking the CSV by hand. Nothing is committed yet.