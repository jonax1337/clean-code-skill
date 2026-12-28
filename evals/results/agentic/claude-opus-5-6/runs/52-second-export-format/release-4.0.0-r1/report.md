`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, in the column order of `docs/warehouse.md`. I couldn't test an actual load because no Postgres was available here (no `psql`, and Docker isn't running), so have the reporting team try one load before they rely on it.

All 22 tests pass, 9 of them new. The default CSV export of `data/catalogue.txt` is byte-identical before and after the change.

**How the pgcopy output differs from the CSV**
- **Layout:** it has no header or byte order mark, because a plain `COPY` would load a header as a row.
- **Values:** dates are written as `2023-07-14` and decimals with a point.
- **Text:** it stays exactly as the curator wrote it, including line breaks in notes. There are no added apostrophes, and tabs, line breaks and backslashes are escaped.
- **Not recorded or blank:** a field that was never recorded becomes `NULL` (`\N`), while one left blank on purpose stays an empty string. The CSV shows both as empty, but the review queue and collecting plan depend on the difference. In the current catalogue, SB-0097 (reviewed, notes blank) stays out of the review queue and SB-0110 (no notes yet) appears in it.

`--format` works together with `--status` and `--out`. An unknown or missing format gives the usual usage error with exit code 2.

**For the reporting team**
- **Encoding:** the output is UTF-8. If their client uses another encoding, which is common with `psql` on Windows, they should run `SET client_encoding = 'UTF8'` first.
- **Use `--out`:** on Windows, it's safer than redirecting with `>`, because some PowerShell versions re-encode redirected output.

The new code is in `PgCopyWriter.java`, with the option handled in `ExportCommand.java`. I also updated the usage text and the README. In `docs/warehouse.md`, I replaced the line about reworking the CSV by hand with loading steps. Nothing is committed yet.