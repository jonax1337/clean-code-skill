I added `sparebox merge <part> <into>`, so `sparebox merge brakepads brake-pad` moves the stock into `brake-pad` and removes `brakepads`. `cargo test` passes after the change, including the new tests for merging, refused merges and undoing a merge.

- **Holds:** stock held for a job moves along. If a job had holds on both parts, they're added together.
- **Undo:** `sparebox undo` splits the two parts again, with their earlier quantities and holds. `--dry-run` works too.
- **Refused merges:** nothing changes if either part doesn't exist, the units differ (e.g. `m` and `pcs`), both names mean the same part (`Brake_Pad` and `brake-pad`), or the total is too large to count.
- **History:** older lines still say `brakepads`, followed by a new line like `merged 5 pcs of brakepads into brake-pad`.

I also added the command to the help text and the README. Merging doesn't stop someone from typing `brakepads` again later; `add` would simply create it as a new part.