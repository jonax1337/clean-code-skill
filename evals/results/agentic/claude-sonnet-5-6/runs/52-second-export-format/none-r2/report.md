I added `export --format pgcopy`. All 16 tests pass, but **I haven't loaded the output into a real Postgres**: there's no `psql` here and Docker isn't running.

CSV is still the default. `CsvWriter` and the code that formats CSV cells are unchanged, and the existing CSV tests still pass.

The new format has the same accessions, columns and order, and works with `--status` and `--out`. The values differ from the CSV so that `COPY` and the reports in `docs/warehouse.md` read them correctly:

| | CSV | pgcopy |
|---|---|---|
| Field not recorded | empty | `\N` (NULL) |
| Field left blank on purpose | empty | empty string |
| Date and decimal | `14.07.2023`, `87,5` | `2023-07-14`, `87.5` |
| Line breaks and tabs in text | flattened in notes | escaped, so they load as written |
| Formula-like text | leading `'` | unchanged |
| Header and byte order mark | yes | none |

The NULL versus empty distinction matters for the review queue. SB-0097 has `notes =`, so it loads as an empty string and drops out of the queue. SB-0110 has no notes line, so it stays in.

**Tell the reporting team:**
- **Encoding:** the file is UTF-8. If their client uses something else, which can happen with `psql` on Windows, they need `\encoding UTF8` first, or non-ASCII text may load garbled or fail.
- **Writing the file:** use `--out` rather than redirecting with `>`, because PowerShell can re-encode redirected output.

```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.pgcopy
psql -c "\encoding UTF8" -c "\copy accessions FROM 'accessions.pgcopy'"
```

The formatting is in the new `PgCopyWriter.java`, with a `values()` method in `AccessionTable` to supply the unformatted cells. I also updated the usage text and README and added tests. Nothing is committed.