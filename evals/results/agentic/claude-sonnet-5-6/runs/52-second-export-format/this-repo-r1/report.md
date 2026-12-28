`export --format pgcopy` now writes the same accessions and columns in Postgres' text format. CSV is still the default, and its output for `data/catalogue.txt` is byte-identical to before. All 18 tests pass, and the 6 new or extended ones failed without the change. **I haven't loaded the output into a real Postgres:** there's no `psql` on the path and Docker isn't running, so try one load before the reporting team relies on it.

**How the output differs from the CSV**
- There's no header or byte order mark, dates look like `2023-07-14`, decimals use a point, and there's no formula apostrophe.
- A field that was never recorded becomes `\N` (`NULL`), while a deliberately blank one stays an empty string. This keeps reviewed accessions with blank notes out of the review queue.
- Notes keep their line breaks and spacing, as `docs/warehouse.md` asks.

`--status` and `--out` work with it too. The new writer is in `PgCopyWriter.java`. `AccessionTable` now provides both the spreadsheet cells and the raw values from one column list. I also updated the usage text, the README and the warehouse doc.

**For the reporting team**
- On Windows, export with `--out accessions.pgcopy` rather than `>` or a pipe in PowerShell, which can change the encoding or line endings.
- The file is UTF-8. If their session uses another client encoding, set `PGCLIENTENCODING=UTF8`, or names with accents or umlauts may load wrongly.

**Catalogue mistakes that would only show up at load time** (the tool doesn't check for them, and I left that alone):
- A duplicate accession code, or a germination value of 1000 or more, makes the load fail.
- A germination value with more than one decimal, such as `87.55`, is silently rounded by their `numeric(4, 1)` column.