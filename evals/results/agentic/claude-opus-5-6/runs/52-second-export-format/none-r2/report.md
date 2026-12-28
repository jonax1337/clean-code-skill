`export --format pgcopy` now writes the same accessions and columns, in the same order, in Postgres' text format. All 19 tests pass. For `data/catalogue.txt`, the default CSV is byte-for-byte the same as before my change. There's no Postgres on this machine, so I haven't run a real `COPY`; it's worth one trial load by the reporting team.

To load it:

    java -cp build/classes seedbank.Main export --format pgcopy --out accessions.pgcopy
    PGCLIENTENCODING=UTF8 psql -c 'COPY accessions FROM STDIN' < accessions.pgcopy

How the output differs from the CSV:
- **Missing or blank:** a field that was never recorded becomes `NULL`, while one left blank on purpose becomes an empty string. The CSV shows both as empty. The review queue needs the difference: reviewed accessions with blank notes drop out, and unreviewed ones stay in.
- **Values:** dates look like `2023-07-14` and decimals like `87.5`. Notes keep their line breaks, tabs and spacing, and text gets no added apostrophe.
- **File:** it is UTF-8 with no header row or byte order mark, since a plain `COPY` would try to load those as data.

`--format` also works with `--status` and `--out`, and an unknown format gives the usual usage error with exit code 2.

The new code is in `PgCopyWriter.java`, with tests. I also updated the usage text and the README, and replaced the "reworks it by hand" note in `docs/warehouse.md` with the loading steps. Nothing is committed yet.