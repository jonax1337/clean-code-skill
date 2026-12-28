`export --format pgcopy` now writes the same accessions and columns in Postgres' text format. All 19 tests pass with `java tools/RunTests.java`. I haven't loaded the output into a real Postgres, because Docker's daemon wasn't running and I found no `psql` on the PATH.

```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.copy
```

It differs from the CSV where the warehouse needs it to:

- **Missing and blank:** a field that was never recorded is `\N` (NULL), and one deliberately left blank is an empty string. So reviewed accessions with blank notes drop out of the review queue, as `docs/warehouse.md` describes.
- **Text:** notes keep their line breaks, and there is no formula apostrophe.
- **Format:** tab-separated, dates as `2023-07-14`, decimal points, no header and no byte order mark.

CSV is still the default. Its output was byte-identical before and after for the current catalogue and for a test catalogue with awkward values. To support both formats, `AccessionTable` still defines the columns once, and each writer now says how to write the values (the new `CellFormat` interface). I also updated the usage text and README and added tests.

**For the reporting team:**
- The file is UTF-8, so their client encoding needs to match. The README shows the `psql` commands: `\encoding UTF8`, then `\copy accessions FROM 'accessions.copy'`.
- On Windows, use `--out` rather than `>`, since PowerShell can re-encode redirected output.

A trial load into a copy of their table is the check still missing.