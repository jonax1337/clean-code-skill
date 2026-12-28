`export --format pgcopy` now works. It writes the same accessions and columns in the same order as the CSV, and works with `--status` and `--out`. All 20 tests pass, and the CSV output for `data/catalogue.txt` is byte-identical to before, both unfiltered and with `--status available`.

**I haven't loaded the output into a real Postgres.** There's no `psql` on the PATH and the Docker daemon isn't running, so a trial `COPY` by the reporting team is the remaining check.

**What the output looks like**, matched to `docs/warehouse.md`:
- There's no header line or byte order mark, since `COPY` would read them as data.
- Dates are `2023-07-14`, decimals use a point, and no apostrophe is added to text that looks like a formula.
- A field that was never recorded loads as `NULL`. A field left blank on purpose loads as an empty string, so reviewed accessions with blank notes drop out of the review queue.
- Notes keep their line breaks, and tabs and backslashes are escaped.

**Loading it:** the file is UTF-8, so the loading session needs to use UTF-8 too, especially on Windows. Use `--out` rather than redirecting with `>` in PowerShell, which can change the encoding.

    java -cp build/classes seedbank.Main export --format pgcopy --out accessions.pgcopy

Then in `psql`:

    \encoding UTF8
    \copy accessions FROM 'accessions.pgcopy'

**Code changes:** `AccessionTable` still defines the column order in one place, and each format now says how to write the values through a small `CellFormat` interface. The new writer is `PgCopyWriter`. I also updated the usage text and the README.