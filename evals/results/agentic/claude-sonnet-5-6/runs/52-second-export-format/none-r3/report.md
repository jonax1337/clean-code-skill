`export --format pgcopy` now works, and all 16 tests pass. I haven't loaded the output into a real Postgres: I found no `psql` or `pg_ctl` on the PATH, and Docker isn't running.

```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.pgcopy
```

The output has the same accessions and columns as the CSV, in the same order, and `--status` works with it. CSV is still the default, and I didn't touch the code that writes it.

It differs from the CSV where their table and queries need it to:

| | CSV (unchanged) | `pgcopy` |
|---|---|---|
| Not recorded | empty cell | `\N` (NULL) |
| Left blank on purpose | empty cell | empty string |
| Dates and decimals | `14.07.2023`, `87,5` | `2023-07-14`, `87.5` |
| Notes | flattened to one line | line breaks kept |
| Layout | header, byte order mark, formula apostrophes | none of these |

The first two rows matter most to them. A converted CSV can't tell those cases apart, so accessions could be wrongly listed in, or missing from, the review queue and collecting plan. It may be worth checking how their manual imports have handled this.

**For the reporting team:**
- **Encoding:** the file is UTF-8, so their client encoding must be UTF-8 too (`\encoding UTF8` in `psql`), especially on Windows.
- **Writing the file:** use `--out` rather than `>`, because Windows PowerShell can change the encoding of redirected output.
- **Reloading:** plain `COPY` only appends, so they need to keep emptying the table before each load.

I also added the option to the usage text and README, and added tests for it. A trial load by the reporting team would cover the check I couldn't run. Nothing is committed.