I added `export --format pgcopy`. All 18 tests pass, and its output loaded with `COPY accessions FROM STDIN` into a local PostgreSQL 16 table created from the SQL in `docs/warehouse.md`. CSV is still the default, and its output was byte-identical before and after on the sample catalogue plus some awkward extra values.

It writes the same accessions and columns as the CSV, with no header row, and works with `--status` and `--out`. The values differ from the CSV where the warehouse needs them to:

| Value | What `pgcopy` writes |
|---|---|
| Not recorded | `\N` (NULL), so the collecting plan and review queue can find it |
| Recorded as blank | empty string, so a reviewed accession with blank notes leaves the review queue |
| Notes | as the curator wrote them, line breaks included |
| Dates and decimals | `2023-07-14`, `87.5` |
| Text starting with `=`, `+`, `-` or `@` | unchanged, without the spreadsheet apostrophe |

The new writer is in `PgCopyWriter.java`. The column order is still defined only in `AccessionTable`, and each format decides how to write the values. I also updated the usage text, the README and the line in `docs/warehouse.md` about reworking the CSV by hand.

Two things to tell the reporting team:
- **Encoding:** the file is UTF-8, so the loading session needs a UTF-8 client encoding (for example `PGCLIENTENCODING=UTF8`). Windows setups may default to something else.
- **PowerShell:** use `--out FILE` rather than `>`, because PowerShell can re-encode redirected output and break the load.

Nothing is committed.