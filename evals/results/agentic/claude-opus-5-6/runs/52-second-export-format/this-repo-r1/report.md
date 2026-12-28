`export --format pgcopy` now writes the accessions in Postgres' text format, ready for a plain `COPY accessions FROM STDIN`. I had no running Postgres here, so **I haven't tested an actual load**. Have the reporting team try one file before relying on it.

All 23 tests pass, 10 of them new. The CSV export of `data/catalogue.txt` is byte-identical to before, and `--format csv` gives the same output as leaving the option out.

**What the output looks like**
- It has the same accessions and column order as the CSV, and works with `--status` and `--out`.
- There is no header line, because a plain `COPY` would load it as a row. There is no byte order mark either.
- Dates are written as `2023-07-14` and decimals as `87.5`.
- Fields that haven't been recorded become `NULL`, while text left blank on purpose stays an empty string. The review queue and collecting plan depend on that difference, and the CSV can't show it.
- Notes arrive as the curator wrote them, including line breaks, tabs and backslashes. The CSV's leading apostrophe for formulas is not added.
- An unknown format is a usage error (exit code 2) and leaves an existing output file untouched.

The new code is in `PgCopyWriter.java`, with the option handled in `ExportCommand.java`. I also updated the usage text, the README and `docs/warehouse.md`. The warehouse page now has a load example in place of the paragraph about reworking the CSV by hand.

**For the reporting team**
- **Encoding:** the file is UTF-8, so the database client must be set to UTF-8 too. The example in the docs does this.
- **Duplicate codes:** the catalogue parser accepts the same code twice, but the table's primary key would reject the whole load. The current catalogue has no duplicates, and I left the parser as it is.
- **Germination values:** the table keeps one decimal place, so Postgres would round a value like `87.55`.