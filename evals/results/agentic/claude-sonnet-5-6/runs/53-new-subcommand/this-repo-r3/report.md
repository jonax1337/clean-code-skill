I added `sparebox merge <part> <into>`, so `sparebox merge brakepads brake-pad` now counts the stock together under `brake-pad` and removes `brakepads`.

```console
$ sparebox merge brakepads brake-pad
merged 4 pcs of brakepads into brake-pad
$ sparebox list
brake-pad               16 pcs
```

**How it behaves**
- Holds move to `brake-pad` too. If a job had holds on both, they're added together.
- `undo` restores both parts with their earlier stock and holds, and `--dry-run` works as with other changes.
- It refuses, and changes nothing, if either part doesn't exist, the units differ, both names mean the same part (`tube` and `Tube`), or the total is too big to count.
- Older history lines still say `brakepads`, since that's what was typed then.

I also updated the help text and README.

**Checks:** `cargo test` passes, including new tests for merging, the refused cases and undo. `cargo clippy` is clean, and I tried a merge and undo with the built program on a throwaway data file. I didn't apply `cargo fmt`, because the existing code isn't formatted that way.

**Worth knowing**
- Merging doesn't stop anyone typing `brakepads` again later: `add brakepads` would create it as a new part. If that keeps happening, remembering merged names as aliases would be a possible next step.
- Once a merge is in the data file, an older copy of `sparebox` can't read that file, so update every copy that uses it.