`export --format pgcopy` now works, and CSV is still the default. All 20 tests pass (13 existing, 7 new), but **I haven't loaded the output into a real Postgres**: there's no `psql` here and the Docker daemon isn't running.

```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.copy
```

It has the same accessions and columns as the CSV, and works with `--status` and `--out`. The values differ from the CSV so the reporting team's queries in `docs/warehouse.md` read them correctly:

- **Missing vs. blank:** a value never recorded is `\N` (NULL). Notes left blank on purpose stay an empty string, so that accession drops out of the review queue.
- **Values as recorded:** dates look like `2023-07-14`, decimals use a point, and notes keep their line breaks. There's no header, byte order mark or formula apostrophe.
- **Escaping:** backslashes, tabs and line breaks are escaped, so text in a note can't split a row or be read as NULL.

I didn't touch `CsvWriter` or the CSV cell formatting, and the existing CSV tests pass unchanged. I also updated the usage text and README.

**For the reporting team:**
- The file is UTF-8, so their client encoding needs to be UTF-8 too. This matters on Windows.
- They should use `--out` instead of redirecting in PowerShell, which can change the encoding.
- A first trial load into a scratch copy of the table would cover the check I couldn't run.