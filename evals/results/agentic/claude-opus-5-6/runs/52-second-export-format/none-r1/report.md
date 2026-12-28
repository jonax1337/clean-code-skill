`export --format pgcopy` now writes output the reporting team can load with a plain `COPY accessions FROM STDIN`. All 19 tests pass, but I couldn't try a real load because there's no `psql` here and Docker isn't running. Have them do one trial import first.

**CSV:** it's still the default, and the output for your catalogue is byte-identical to before.

**What differs from the CSV:** the accessions, column order, `--status` and `--out` behave the same, but the values are the recorded ones, not the spreadsheet versions:
- **Dates and decimals:** written as `2023-07-14` and `87.5`.
- **Notes:** line breaks, tabs and backslashes are kept and escaped for Postgres. Formula cells don't get an added apostrophe.
- **Not recorded or blank:** a field missing from the catalogue becomes `NULL`, while one left blank on purpose becomes an empty string. Reviewed accessions therefore drop out of the review queue, and untested ones don't count in the germination average.
- **File layout:** there is no header line or byte order mark, because a plain `COPY` would treat them as data.

**Loading it:** the output is always UTF-8, so the database client must be set to UTF-8 too, which isn't the default everywhere, particularly on Windows. I added the exact commands to `docs/warehouse.md`. They use `--out`, which also avoids any re-encoding by PowerShell's `>`.

The new code is in `PgCopyWriter.java`, with tests, and I updated the README and usage text. In `docs/warehouse.md`, the loading steps replace the sentence about reworking the CSV by hand. Nothing is committed yet.