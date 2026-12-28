`export --format pgcopy` now writes output meant for a plain `COPY accessions FROM STDIN`. I couldn't try it on a real PostgreSQL because there is no `psql` here and Docker isn't running, so do one trial load before the team relies on it.

**What it writes**
- It exports the same accessions and columns as the CSV, in the same order. There is no header line, because a plain `COPY` would load it as a row.
- Fields that haven't been recorded become `NULL`, and fields left blank on purpose stay as empty text. The collecting plan and review queue depend on that difference, and the CSV loses it.
- Dates are ISO (`2023-07-14`), decimals use a point, and line breaks, tabs and backslashes in notes are kept. The spreadsheet apostrophes and byte order mark are left out.
- `--status` and `--out` work with it. An unknown or missing format gives the usual usage error with exit code 2.

The new code is in `PgCopyWriter.java`, with the option handled in `ExportCommand.java`. I also updated the usage text, the README and `docs/warehouse.md`, which now has the load commands instead of the note about reworking the CSV by hand.

**Checks**
- `java tools/RunTests.java` passes all 24 tests, 11 of them new. As a spot check, I removed the backslash escaping and two of the new tests failed as they should.
- For `data/catalogue.txt`, the CSV is byte-identical to before, both by default and with `--format csv`.

**For the reporting team**
- **Encoding:** the output is always UTF-8. If their connection uses another encoding, they need `PGCLIENTENCODING=UTF8`.
- **Use `--out`:** some shells, such as Windows PowerShell 5.1, re-encode output redirected with `>`.
- **Bad catalogue data:** the parser accepts duplicate codes and germination values of 1000 or more. The table would reject either one, and the whole load would fail. I left the parser alone because that is separate from this change.