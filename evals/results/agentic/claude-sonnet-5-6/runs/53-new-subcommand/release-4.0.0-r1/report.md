I added `sparebox merge <from> <into>`. `sparebox merge brakepads brake-pad` adds the stock of `brakepads` to `brake-pad`, moves its holds over and removes `brakepads`. If one job had both parts on hold, the two quantities are added together.

- **Undo and dry run:** `sparebox undo` brings `brakepads` back with its stock and holds. `sparebox --dry-run merge brakepads brake-pad` shows what would happen without changing anything.
- **Refused merges:** nothing changes if either part doesn't exist, the units differ (`m` and `pcs`), both names mean the same part (`Brake_Pad` and `brake-pad`), or the total is too big to count.
- **History:** older entries still say `brakepads`, followed by a line such as `merged 5 pcs of brakepads into brake-pad`.

I also updated the help text and the README, and added tests in `tests/merge.rs`. `cargo test` passes, and `cargo clippy --all-targets` finishes without warnings. I haven't committed anything.

`merge` cleans up a duplicate but doesn't prevent the next one: `sparebox add brakepads 1` would create the part again. If that keeps happening, `add` could require an extra flag to create a new part, or warn when the name is close to an existing one.