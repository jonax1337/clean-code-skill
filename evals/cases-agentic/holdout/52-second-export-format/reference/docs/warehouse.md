# The accessions table in the warehouse

The reporting team owns the PostgreSQL database. This is the table they keep for us:

```sql
CREATE TABLE accessions (
    code             text PRIMARY KEY,
    species          text NOT NULL,
    common_name      text,
    collected_on     date,
    locality         text,
    altitude_m       integer,
    germination_pct  numeric(4, 1),
    seeds            integer NOT NULL,
    status           text NOT NULL,   -- 'available' or 'exhausted'
    notes            text             -- as the curator wrote them, line breaks included
);
```

The columns are the ones of the CSV export, in the same order. The table is emptied before each load.

## Who reads it

- The *collecting plan* lists accessions whose `locality` or `collected_on` `IS NULL`, so that someone asks the
  collector.
- The *review queue* lists accessions whose `notes IS NULL`. A curator who has reviewed an accession and has nothing to
  say leaves the notes blank, and the accession drops out of the queue.
- The *germination report* averages `germination_pct` per species. Accessions that were not tested yet do not count.

## Loading it

`export --format pgcopy` writes a file that a plain `COPY` reads:

```sql
COPY accessions FROM STDIN;
```
