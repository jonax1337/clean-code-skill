I added `export --format pgcopy`. All 18 tests pass, but **I haven't loaded the output into a real Postgres**: I found no `psql` or `postgres` on your PATH, and Docker isn't running.

```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.pgcopy
```

It writes the same accessions and columns as the CSV, in the same order, and works with `--status`. CSV is still the default, and I didn't touch the code that produces it.

The values differ from the CSV in ways that matter for the reports in `docs/warehouse.md`:

| Case | CSV | `pgcopy` |
|---|---|---|
| Not recorded | empty cell | `\N` (NULL) |
| Notes left blank on purpose | empty cell | empty string, so it drops out of the review queue |
| Line breaks in notes | flattened to spaces | kept |
| Dates and decimals | `14.07.2023`, `87,5` | `2023-07-14`, `87.5` |
| Text starting with `=`, `+`, `-` or `@` | gets a leading apostrophe | unchanged |

There's also no header line or byte order mark, since plain `COPY` would read them as data.

**For the reporting team:**
- **Encoding:** the file is UTF-8, so they should load it with the client encoding set to `UTF8`, especially on Windows. The README has an example command.
- **Creating the file:** use `--out` rather than `>` in PowerShell, which can change the encoding.
- **First load:** try it on a scratch copy of the table, since that's the step I couldn't test.

The new code is in `PgCopyWriter.java`. It lists the columns itself, so a new column has to be added there as well as in `AccessionTable`. I also added tests and updated the usage text and README. Nothing is committed.