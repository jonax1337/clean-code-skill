I added the command: `sparebox merge brakepads brake-pad` moves the stock into `brake-pad` and removes `brakepads`. Tests pass with `cargo test` and clippy is clean. I didn't run it against your real data file, so you can preview it there first with `sparebox --dry-run merge brakepads brake-pad`.

- **Holds:** anything on hold for `brakepads` moves to `brake-pad`, and holds for the same job are added together.
- **Undo:** `sparebox undo` splits the two parts again, with their earlier stock and holds. `history` shows the merge as `merged 5 pcs of brakepads into brake-pad` (the 5 is an example).
- **Refused merges:** nothing changes if either part doesn't exist, the units differ, both names are the same part (such as `Brake_Pad` and `brake-pad`), or the total is too large to count.

I also updated the help text and README, and added tests for the merge, the refusals, undo and saving to the data file.

Two things to keep in mind:
- **The old spelling can come back.** A later `sparebox add brakepads 2` creates `brakepads` as a new part again. If that keeps happening, the command could remember merged names as aliases.
- **Other copies of `sparebox`:** once a merge is in the data file, an older build can't read the file, even after other changes. Undoing the merge removes that line. Update any other computer that uses the same file.