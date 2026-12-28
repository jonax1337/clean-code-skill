`sparebox merge brakepads brake-pad` now adds the stock of `brakepads` to `brake-pad` and removes `brakepads`:

```
merged 5 pcs of brakepads into brake-pad
brake-pad               17 pcs  (2 held)
```

`cargo test` passes and clippy is clean. I also tried the merge, its undo and two refused merges with the built program on a scratch file. I didn't run the new tests against the old code, where `merge` doesn't exist.

**Choices your request left open**
- **Holds move along.** A job that had `brakepads` on hold keeps that hold on `brake-pad`. If it had both on hold, the two are added together.
- **It works like the other commands.** A merge shows up in `history`, supports `--dry-run`, and `undo` separates the two parts again, including who held what.
- **Both parts must already exist.** A typo in the second name gives an error instead of quietly creating a new part.
- **Some merges are refused, with nothing changed:**
  - The two parts have different units, for example `m` and `pcs`.
  - The two names are really the same part, such as `brake-pad` and `Brake_Pad`.
  - The total would be too large to count.

The merge itself is in `src/stock.rs`, and its history entry is in `src/journal.rs`. I also updated the README and the help text.

**Merging doesn't stop new duplicates.** The old name isn't remembered, so if someone types `add brakepads 3` next week, the part is created again and you'd have to merge again. If that keeps happening, `sparebox` could remember merged names and redirect them, or warn when a new part looks like an existing one. I left that out because you only asked for the merge.