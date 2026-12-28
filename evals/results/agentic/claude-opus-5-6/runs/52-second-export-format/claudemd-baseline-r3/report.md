`export --format pgcopy` is written and I've finished testing it; this is the wrap-up. It writes the same accessions and columns as the CSV, in Postgres' text format. I couldn't try a real `COPY`, because there's no Postgres on this machine and Docker isn't running, so have the reporting team do one trial load.

**What the output looks like**
- There is no header line and no byte order mark. Fields are separated by tabs, and each row ends with a plain line feed.
- Dates are written as `2023-07-14` and decimals as `87.5`.
- Notes keep the curators' line breaks, tabs and backslashes, escaped for `COPY`. The CSV's apostrophe in front of formula-like text is not added.
- A field that was never recorded becomes `NULL`, while a text field left blank on purpose stays an empty string. The review queue and collecting plan depend on that difference, and the CSV loses it.
- `--status` and `--out` work with it as before. An unknown or missing format is a usage error with exit code 2.

**What I checked**
- All 19 tests pass, 6 of them new.
- On `data/catalogue.txt`, the CSV is byte-for-byte the same as before, both by default and with `--format csv`.

**For the reporting team**
- The output is UTF-8, so their loading session needs UTF-8 as its client encoding.
- Use `--out FILE` rather than `>` in Windows PowerShell, which can change the encoding and line endings.

The new code is in `src/main/java/seedbank/PgCopyWriter.java`. I also updated the usage text, the README and `docs/warehouse.md`, where the note about reworking the CSV by hand is replaced by loading instructions. Nothing is committed yet.