`export --format pgcopy` now writes the accessions so the reporting team can load them with a plain `COPY accessions FROM STDIN`. All 19 tests pass, including the unchanged CSV ones. I didn't load the output into a real PostgreSQL because there is no `psql` here, so do one trial load before they rely on it.

**What the new format writes**
- **Rows and columns:** the same accessions as the CSV, in the same column order, and it works with `--status` and `--out`. There is no header line, because a plain `COPY` would try to load it as a row.
- **Missing or blank:** a value that was never recorded becomes `NULL` (`\N`), while a text field left blank on purpose becomes an empty string. This keeps their collecting plan and review queue correct: SB-0097 (blank notes) drops out of the queue, and SB-0110 (no notes yet) stays in it.
- **Values:** dates look like `2023-07-14` and decimals like `87.5`. Notes keep their line breaks, and text doesn't get the apostrophe the CSV adds against formulas.

**CSV:** it is still the default, and I didn't touch the code that writes it. An unknown format gives the usual usage error with exit code 2.

**For the reporting team**
- The file is UTF-8, so on Windows they may need to set `PGCLIENTENCODING=UTF8` for `psql`.
- The load commands are in `docs/warehouse.md`, where they replace the note about reworking the CSV by hand.

The new code is in `PgCopyWriter.java`. I also updated the README and the usage text, and nothing is committed yet.