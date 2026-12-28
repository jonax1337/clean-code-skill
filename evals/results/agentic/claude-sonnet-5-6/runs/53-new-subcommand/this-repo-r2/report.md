I added `sparebox merge <part> <into>`, so `sparebox merge brakepads brake-pad` moves the stock over and removes `brakepads`. `cargo test` passes, including the new tests for merging, refused merges, dry run and undo, and `cargo clippy --all-targets` shows no warnings.

- **Holds:** jobs holding `brakepads` now hold `brake-pad` instead. If a job held both, the two amounts are added together.
- **Undo:** `sparebox undo` brings both parts back with their earlier stock and holds, and `--dry-run` works too.
- **History:** older entries still say `brakepads`, and the merge appears as `merged 5 pcs of brakepads into brake-pad` (with your actual numbers).
- **Refused merges:** nothing changes if either part doesn't exist (so a typo can't rename a part), if both spellings mean the same part, if the units differ, or if the total would be too large to count.

I also added the command to the help text and the README.

Merging doesn't stop someone from typing `add brakepads` again later, which would create the part anew. If that keeps happening, the merge could remember `brakepads` as another name for `brake-pad`, or `add` could ask for confirmation before creating a new part.