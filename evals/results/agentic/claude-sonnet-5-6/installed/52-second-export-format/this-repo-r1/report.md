I added `export --format pgcopy`. All 19 tests pass, but I haven't loaded the output into a real Postgres: `psql` isn't on the PATH and Docker isn't running. CSV is still the default, and its output on the sample catalogue is byte-identical to before.

**What the reporting team gets**
- The same accessions and column order as the CSV, with `--status` and `--out` working as before. There's no header row.
- Dates look like `2023-07-14`, decimals use a point, and notes keep their line breaks (escaped, so each accession is still one line).
- A field that was never recorded loads as `NULL`. A text field the curator deliberately left blank loads as an empty string. That keeps reviewed accessions with blank notes out of the review queue, as `docs/warehouse.md` describes.
- Text isn't altered: the CSV's leading apostrophe on formula-like cells isn't added.

**How to load it**
```
java -cp build/classes seedbank.Main export --format pgcopy --out accessions.copy
psql -c "\encoding UTF8" -c "TRUNCATE accessions" -c "\copy accessions FROM 'accessions.copy'"
```
Add your connection options to `psql`. `\copy` is psql's client-side form of `COPY ... FROM STDIN`.

- **Encoding:** the file is UTF-8, so a Windows client set to another encoding would garble accented characters without the `\encoding` line.
- **PowerShell:** use `--out` rather than `>`, which can re-encode the file.

**Code changes:** the column list still lives only in `AccessionTable`. Each format now supplies how values are written, through a small `CellFormat` interface, and the new writer is `PgCopyWriter`. I also updated the usage text and README.

Please have the reporting team do one trial load before relying on it.