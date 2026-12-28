`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, ready for a plain `COPY accessions FROM STDIN`. I couldn't test an actual load: there is no `psql` here and Docker isn't running. Have the reporting team try it once before they rely on it.

**What it writes**
- There is no header, because a plain `COPY` would load it as a row. There is also no byte order mark, and lines end with a line feed only.
- Dates look like `2023-07-14` and decimals like `87.5`.
- A field that isn't recorded becomes `NULL` (`\N`), while a text left blank on purpose becomes an empty string. The review queue and collecting plan depend on that difference, and the CSV loses it.
- Notes keep their line breaks, tabs and repeated spaces, and don't get the CSV's leading apostrophe.

**CSV:** it is still the default. Its output for `data/catalogue.txt` is byte-identical before and after the change.

**Code and docs:** the new format is in `PgCopyWriter.java`, and `ExportCommand` picks the format. An unknown or missing format value ends with exit code 2 and the usage text, like the other options. I updated the usage text, the README and `docs/warehouse.md`, which now has the load commands.

**Tests:** `java tools/RunTests.java` passes all 24 tests, 11 of them new.

**For the reporting team**
- Use `--out FILE` as documented. Redirecting with `>` in Windows PowerShell 5 re-encodes the output.
- The file is UTF-8, so if `psql` is set to another encoding, set `PGCLIENTENCODING=UTF8`.

**Left alone:** the catalogue parser accepts the same accession code twice. The CSV shows both rows, but `code` is the table's primary key, so Postgres would reject the whole load. Rejecting duplicates when the catalogue is read would catch this earlier, but it would affect every command. Do you want that?