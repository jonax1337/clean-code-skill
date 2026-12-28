`export --format pgcopy` now works, and its output loads with a plain `COPY accessions FROM STDIN`. CSV is still the default, and I didn't touch the CSV writing code.

The new format carries what's in the catalogue, not the spreadsheet version of it, so their reports read it correctly:

| Value | CSV (unchanged) | `pgcopy` |
|---|---|---|
| Not recorded | empty cell | `NULL` |
| Blank on purpose (`notes =`) | empty cell | empty string, so it stays out of the review queue |
| Date and decimal | `14.07.2023`, `87,5` | `2023-07-14`, `87.5` |
| Notes with line breaks | joined into one line | line breaks kept |
| Text starting with `=`, `+`, `-` or `@` | leading apostrophe | unchanged |

There's no header line or byte order mark. The new writer is in `PgCopyWriter.java`, and I updated the usage text and README.

**Checks**
- `java tools/RunTests.java`: all 21 tests pass, including the new ones.
- I created the table from `docs/warehouse.md` in a temporary PostgreSQL 16 cluster and loaded both the real catalogue (3 rows) and a made-up row with tabs, backslashes and umlauts. Both loaded, and the values read back as expected. I removed the cluster afterwards.

**For the reporting team**
- The file is UTF-8, so if their `psql` defaults to another encoding (common on Windows), they should set `PGCLIENTENCODING=UTF8`.
- On Windows, create the file with `--out FILE` rather than PowerShell's `>`, which can change the encoding.

Nothing is committed yet.