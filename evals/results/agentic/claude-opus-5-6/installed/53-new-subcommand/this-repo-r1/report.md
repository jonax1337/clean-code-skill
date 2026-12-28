`sparebox merge brakepads brake-pad` now adds the `brakepads` stock to `brake-pad` and removes `brakepads`. `cargo test` passes, including the new tests, and clippy is clean. Nothing is committed yet.

```console
$ sparebox merge brakepads brake-pad
merged 5 pcs of brakepads into brake-pad
```

**What else it does**
- **Holds move along:** if a job has both parts on hold, the two amounts are added up.
- **History, `undo` and `--dry-run` work as for the other commands:** `undo` brings `brakepads` back with its own stock and holds.
- **Help and README** list the new command.

**When it refuses, leaving the stock unchanged**
- **Either part doesn't exist:** a typo in the second name therefore can't create a new part. This also means you can't use `merge` to rename a part.
- **The units differ**, such as pieces and metres, as in the README's rule for adding stock.
- **Both names are the same part**, such as `Brake_Pad` and `brake-pad`. This counts as a typing mistake (exit code 2).
- **The total would be too large to count.**

**Worth knowing**
- **It doesn't prevent new duplicates:** `sparebox add brakepads 3` will create the part again after a merge. If that keeps happening, `merge` could remember the old name as an alias.
- **Update every copy of sparebox that shares the data file:** after a merge, the file contains a new kind of history line that older versions can't read.
- **Building now needs Rust 1.88 or newer**, because of a standard library function I used (`as_chunks`).