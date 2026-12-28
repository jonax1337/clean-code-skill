I added the option and the tests pass. I'm only writing up the summary now.

`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, for `COPY accessions FROM STDIN`. CSV is still the default, and `CsvWriter` is unchanged.

`java tools/RunTests.java` ran all 19 tests with no failures, and I checked the `pgcopy` output on the sample catalogue. **I haven't loaded it into a real Postgres:** I found no `psql` here and Docker isn't running. A trial load by the reporting team would be worthwhile.

The output differs from the CSV in ways that matter for their reports:

| Value | CSV | `pgcopy` |
|---|---|---|
| Not recorded | empty | `\N` (NULL) |
| Left blank on purpose | empty | empty string, so a reviewed accession with blank notes stays out of the review queue |
| Notes with line breaks | flattened to one line | line breaks kept |
| Dates and decimals | `14.07.2023`, `87,5` | `2023-07-14`, `87.5` |
| Text starting with `=`, `+`, `-` or `@` | gets a leading `'` | unchanged |

There is also no header line or byte order mark.

**Tell the reporting team about encoding:** the file is UTF-8. If their client uses another encoding, which can happen with `psql` on Windows, names with accents or umlauts may load garbled. This form avoids that:

```
\copy accessions FROM 'accessions.pgcopy' WITH (ENCODING 'UTF8')
```

Create the file with `--out accessions.pgcopy` rather than `>`, because Windows PowerShell can re-encode redirected output.

The new writer is in `PgCopyWriter.java`. I also updated the usage text and the README.