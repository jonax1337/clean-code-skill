`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, for a plain `COPY accessions FROM STDIN`. CSV is still the default, and on the current catalogue its output is byte for byte what the old code produced.

```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.copy
```

**How it differs from the CSV**, based on the table and reports in `docs/warehouse.md`:
- There is no header line, dates are `2023-07-14` and decimals use a point.
- A field that was never recorded loads as `NULL`, while one left blank on purpose loads as empty text. The collecting plan and review queue depend on this.
- Notes keep their line breaks, and tabs and backslashes are escaped.
- Text that looks like a formula gets no leading apostrophe.

The new writer is `PgCopyWriter.java`. I also updated the usage text, the README and `docs/warehouse.md`, including its sentence about reworking the CSV by hand.

All 19 tests pass with `java tools/RunTests.java`. **I haven't loaded the output into a real Postgres**, because Docker wasn't running and I found no `psql`. One trial `COPY` by the reporting team would settle that.

**Tell the reporting team:**
- **Encoding:** the file is UTF-8. If their client uses another encoding, which can happen with `psql` on Windows, they need to set `PGCLIENTENCODING=UTF8`, or accented characters may load wrong.
- **PowerShell:** they should use `--out` rather than `>`, which can re-encode the file in PowerShell.

**Not checked by the export:** the catalogue reader doesn't reject duplicate accession codes or a germination value too large for `numeric(4, 1)`. Either would make the whole `COPY` fail. A value with more than one decimal would be rounded by Postgres. The sample catalogue has none of these. Since the table is emptied before each load, they should empty and load in one transaction, so a failed load doesn't leave it empty.