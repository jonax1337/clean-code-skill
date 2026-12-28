`export --format pgcopy` now writes the accessions so that `COPY accessions FROM STDIN` should load them without rework. I haven't loaded the output into a real Postgres, because none was available here, so have the reporting team do one trial import.

All 21 tests pass (13 existing, 8 new). The default CSV for `data/catalogue.txt` is byte-identical to what it was before the change.

**What the new format does**
- It has the same accessions and column order as the CSV, and works with `--status` and `--out`.
- There is no header line, because a plain `COPY` would load it as a row. There is no byte order mark either.
- Dates are written as `2023-07-14` and decimals as `87.5`.
- Spreadsheet changes such as the leading apostrophe are left out. Notes keep their line breaks and tabs, as `docs/warehouse.md` asks.
- A field that was never recorded becomes `NULL`, while one left blank on purpose becomes an empty string. The CSV shows both as empty, but the review queue needs the difference: reviewed accessions with blank notes drop out, and unreviewed ones stay in.

An unknown or missing format value is a usage error with exit code 2, like the other options.

The new code is in `PgCopyWriter.java`, with the option handled in `ExportCommand.java`. I also updated the usage text, the README and `docs/warehouse.md`, where a short `psql` loading example replaces the sentence about reworking the CSV by hand.

**For the reporting team**
- **Encoding:** the output is UTF-8, so the database client has to use UTF-8 too. The example sets this with `\encoding UTF8`.
- **Windows:** use `--out FILE` rather than `>` in PowerShell, which can change the encoding and line endings.