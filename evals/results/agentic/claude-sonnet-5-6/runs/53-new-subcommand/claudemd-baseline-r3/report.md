I added `sparebox merge <from> <into>`, so `sparebox merge brakepads brake-pad` counts the stock together under `brake-pad` and removes `brakepads`. `cargo test` passes after the change, including new tests for merging, refused merges, dry runs and undo.

- **Holds move too.** Anything a job had on hold of `brakepads` is now held on `brake-pad`, added to what that job already held there.
- **Undo and dry run work.** `undo` brings `brakepads` back with its old stock and holds, and `--dry-run` only shows what would happen.
- **Some merges are refused, with nothing changed:** a missing part, a part merged into itself (such as `brake-pad` and `Brake_Pad`), different units, or a total too large to count.
- **History keeps the old name.** Earlier entries still say `brakepads`, followed by a line such as `merged 5 pcs of brakepads into brake-pad`.

I also updated the help text and README. Merging doesn't stop someone from typing `add brakepads` again later, which would create the part anew.