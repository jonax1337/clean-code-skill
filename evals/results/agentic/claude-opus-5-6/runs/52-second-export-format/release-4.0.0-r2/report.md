`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, ready for a plain `COPY accessions FROM STDIN`. I haven't loaded it into a real PostgreSQL: there is no `psql` here and Docker isn't running. Have the reporting team try one load before they rely on it.

**What the output looks like**
- There is no header or byte order mark. Fields are separated by tabs, dates look like `2023-07-14` and decimals like `87.5`.
- A field that was never recorded becomes `NULL`, while one left blank on purpose becomes an empty string. Reviewed accessions with blank notes therefore drop out of the review queue, and unrecorded ones stay in it.
- Notes keep their line breaks and tabs, and backslashes are escaped. The CSV's leading apostrophe for formulas is not added.

**CSV is unchanged:** it is still the default. Exporting `data/catalogue.txt` before and after the change gave identical output.

**Tests:** `java tools/RunTests.java` passes all 22 tests, 9 of them new. They cover nulls and blanks, escaping, `--format` combined with `--status` and `--out`, and wrong or missing format values, which exit with code 2 like other usage errors.

**Code and docs:** the new code is in `PgCopyWriter.java`, and `ExportCommand` picks the format. I updated the usage text and README. In `docs/warehouse.md` I replaced the line about reworking the CSV by hand with a load command.

**For the reporting team**
- **Encoding:** the file is UTF-8, so the documented command sets `PGCLIENTENCODING=UTF8`. Without it, `psql` on Windows may misread umlauts.
- **Use `--out FILE`:** redirecting with `>` in Windows PowerShell 5.1 re-encodes the output as UTF-16.
- **Rounding:** `germination_pct` is `numeric(4, 1)`, so Postgres rounds anything with more than one decimal place when loading. The export writes the value as recorded.

Nothing is committed yet.