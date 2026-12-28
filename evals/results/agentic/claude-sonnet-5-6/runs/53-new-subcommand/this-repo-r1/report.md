I added `sparebox merge <from> <into>`. `sparebox merge brakepads brake-pad` moves the stock and any job holds into `brake-pad`, and `brakepads` disappears from the stock. If a job had both parts on hold, the two holds are added together.

It works like your other changing commands: it shows up in `history`, `--dry-run` previews it, and `undo` brings back both parts with their original holds. I also updated the help text and the README.

It refuses, and changes nothing, when:
- **Either part doesn't exist.** A typo in the target won't silently rename your part.
- **Both names are the same part**, such as `brake-pad` and `Brake_Pad`.
- **The units differ**, for example `m` and `pcs`.
- **The total would be too large to count.**

`cargo test` passes, including new tests for the merge, its refusals, dry run and undo, and `cargo clippy --all-targets` shows no warnings. `cargo fmt --check` reports differences, including in code I didn't touch, so I didn't reformat anything.

Two things to know:
- **The old spelling can come back.** `merge` cleans up a duplicate but doesn't remember it, so a later `add brakepads 3` creates the part again. If that keeps happening, aliases or a warning when a new part looks like an existing one would help. I can add either.
- **Older versions can't read a merge.** Once you've merged, an older `sparebox` will reject the data file, even if you undo nothing else. This only matters if more than one copy of the program uses the same file.