I added `sparebox merge <part> <into>`, and `cargo test` passes, including the new tests. To fix your duplicate:

```console
$ sparebox merge brakepads brake-pad
```

- **What moves:** the stock of `brakepads` is added to `brake-pad`, and so is anything jobs have on hold. If one job holds both, the two amounts are added together. `brakepads` is then removed.
- **Undo:** `sparebox undo` brings `brakepads` back with its old stock and holds. `--dry-run` also works with `merge`.
- **When it refuses:** it stops without changing anything if either part doesn't exist or their units differ. It also refuses to merge a part into itself, such as `brake-pad` and `Brake_Pad`, which would otherwise risk deleting the stock.
- **History:** older entries still say `brakepads`, followed by a line like `merged 5 pcs of brakepads into brake-pad` (the number depends on your stock).

I also updated the help text and README. Nothing is committed.

`merge` cleans up a duplicate but doesn't prevent the next one: if someone types `add brakepads 2` afterwards, it creates the part again. If that keeps happening, `add` could remember merged names and redirect them, or ask for confirmation before creating a new part. I haven't done either.