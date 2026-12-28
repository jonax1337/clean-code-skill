I added `sparebox merge <part> <into>`. After `sparebox merge brakepads brake-pad`, the stock is counted together under `brake-pad` and `brakepads` is gone. All 18 tests pass with `cargo test`, and clippy shows no warnings. Nothing is committed yet.

**How it behaves**
- **Holds move along:** if a job has both parts on hold, its quantities are added up.
- **History and undo:** a merge shows up in `history` as `merged 5 pcs of brakepads into brake-pad`. `undo` splits the stock and holds back exactly as they were, and `--dry-run` works too.
- **A merge is refused, and nothing changes, when:**
  - either part doesn't exist, so a typo in the second name can't create a new part
  - the units differ, such as metres and pieces
  - the combined stock would be too large to count
  - both names are the same part, such as `tube` and `Tube`

I added tests for the merge itself, holds, refusals, undo and dry run. The help text and README now cover the command.

**Good to know**
- **Older versions:** a merge adds a new kind of history line to `sparebox.txt`. Older sparebox versions will refuse to read the file while that line is in it, so update every computer that shares it.
- **Duplicates can come back:** the old name isn't remembered, so `add brakepads 3` would create the part again. If that keeps happening, `merge` could also save the old name as an alias, which I left out because you didn't ask for it.