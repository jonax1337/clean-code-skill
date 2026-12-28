`export --format pgcopy` now writes the same accessions and columns in Postgres' text format, and `--format csv` is still the default. All 20 tests pass, and the CSV for the sample catalogue is byte-identical to what it was before. **I haven't loaded the output into a real Postgres:** there's no `psql` here and Docker isn't running, so one trial load by the reporting team is worth doing.

The new output differs from the CSV where their table and reports need it to:

| Value | CSV | pgcopy |
|---|---|---|
| Not recorded | empty | `\N` (NULL) |
| Blank on purpose | empty | empty string |
| Date | `14.07.2023` | `2023-07-14` |
| Decimal | `87,5` | `87.5` |
| Line breaks in notes | flattened to spaces | kept, written as `\n` |

There's also no header line, byte order mark or formula apostrophe. The NULL versus blank difference is what lets a reviewed accession with blank notes drop out of their review queue.

**To pass on to the reporting team:** the file is UTF-8, so their client encoding must be UTF-8 too, or names with umlauts and the like will be garbled or rejected. Write the file with `--out` rather than redirecting with `>`, because PowerShell can re-encode redirected text. The README now has a `psql` command that sets the encoding.

**Changes:**
- The new writer is `PgCopyWriter.java`.
- `AccessionTable` now defines each column once and provides both the CSV text and the raw value, so the two formats can't drift apart in column order.
- I added tests, and updated the usage text and README.

Nothing is committed.