`sparebox merge brakepads brake-pad` now works: it adds the `brakepads` stock to `brake-pad` and removes `brakepads`.

- **Holds:** jobs that had `brakepads` on hold now hold `brake-pad` instead. If a job held both, the two amounts are added together.
- **Undo:** `undo` brings both parts back with their old quantities and holds, and `--dry-run` works too. Older history lines still say `brakepads`, since that's what was typed then.
- **Refused merges:** nothing changes if either part doesn't exist, the units differ (say `m` and `pcs`), both names mean the same part, or the total is too large to count.

I added four tests in `tests/merge.rs`, extended the existing help and data-file tests to cover `merge`, and added a line to the README. `cargo test` passes and `cargo clippy --all-targets` shows no warnings. `cargo fmt --check` already reported differences before my change, so I didn't run the formatter over your files. I only ran it against test data, so your real stock is still unmerged until you run the command.

A merge doesn't stop anyone from typing `brakepads` again later: `add brakepads 2` would create it as a new part. If that keeps happening, `add` could warn when a new name looks very similar to an existing one. I haven't built that.