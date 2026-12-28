`export --format pgcopy` now writes the accessions in Postgres' text format, ready for a plain `COPY accessions FROM STDIN`. All 20 tests pass, 7 of them new. The default CSV export of `data/catalogue.txt` is byte-identical to before. There was no Postgres available here, so I haven't tried a real `COPY`; do one trial load before the reporting team relies on it.

**What the output looks like**
- It has the same accessions, order and columns as the CSV, and `--status` and `--out` work with it too. There is no header line, because a plain `COPY` would load it as data.
- Values are written for the database: dates like `2023-07-14`, decimal points, no byte order mark and no apostrophe in front of formula-like text.
- Notes keep their line breaks. Tabs, line breaks and backslashes are escaped.
- **Blank and missing values stay distinct:** a field that was never recorded becomes `NULL`, and a text left blank on purpose becomes an empty string. The review queue and collecting plan depend on this, and the CSV shows both as empty.

An unknown or missing format value gives the usual usage error with exit code 2.

**For the reporting team**
- The output is always UTF-8, so their client encoding must be UTF-8 too. I added a `psql` example to `docs/warehouse.md`.
- On Windows, use `--out FILE` rather than redirecting with `>`, since PowerShell can change the encoding and line endings.
- `germination_pct` is `numeric(4, 1)`, so Postgres will round any value with more than one decimal. The export writes the value as it was recorded.

The new code is in `PgCopyWriter.java`, with the option handled in `ExportCommand.java`. I also updated the README and usage text, and replaced the note in `docs/warehouse.md` about reworking the CSV by hand. Nothing is committed yet.