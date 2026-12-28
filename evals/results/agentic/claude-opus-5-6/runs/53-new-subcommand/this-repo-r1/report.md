I added `sparebox merge <part> <into>`. `sparebox merge brakepads brake-pad` adds the stock of `brakepads` to `brake-pad` and removes `brakepads`. All tests pass and clippy is clean; nothing is committed yet.

**How it behaves**
- **Holds:** they move along with the stock. If a job has 2 on hold of `brakepads` and 4 of `brake-pad`, it has 6 of `brake-pad` afterwards.
- **History, undo and dry run:** a merge shows up in `history` as `merged 5 pcs of brakepads into brake-pad`. `undo` splits stock and holds exactly as they were, and `--dry-run` works too.
- **Refused merges:** these change nothing. A merge is refused if:
  - either part doesn't exist
  - the units differ
  - the total is too large to count
  - both names are the same part, e.g. `brake-pad` and `Brake_Pad` (exit code 2, the others 1)

I updated the README and `sparebox help`. The new tests cover each of these cases. When I deliberately broke moving the holds, for the merge and for its undo, they failed as they should.

**Worth knowing**
- **Duplicates can come back:** the old name isn't remembered, so `add brakepads 3` creates `brakepads` again and you'd have to merge again. If that keeps happening, `add` could treat merged names as aliases or warn about similar names. I left that out because you didn't ask for it.
- **Merging into a new name doesn't work:** the second part has to exist, so a typo there can't create yet another part.
- **Older versions:** once a merge is in the history, an older `sparebox` can't read that data file. This only matters if several computers share it.