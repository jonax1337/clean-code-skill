`sparebox merge brakepads brake-pad` now adds the stock of `brakepads` to `brake-pad` and removes `brakepads`. `cargo test` passes (18 tests) and clippy reports nothing. I haven't committed anything or run it on your real data file.

- **Holds:** anything a job has on hold moves along. If a job has holds on both parts, they are added together.
- **Undo, history and dry run:** all three work as with the other commands. `undo` brings the old part back with its exact stock and holds.
- **When it refuses:** nothing changes in any of these cases:
  - Either part doesn't exist, so a typo in the second name can't create yet another part.
  - The two parts have different units.
  - Both names are the same part (`merge tube Tube`).
  - The total would be too large to count.

**Good to know**
- `brakepads` isn't remembered as another name for `brake-pad`. If someone types `add brakepads 3` later, the part is created again and you'd have to merge again.
- Older history lines still say `brakepads`, since that is what was typed at the time.
- Once a merge is in the history, an older version of sparebox can't read the data file. If several computers share the file, update them all first.

The logic is in `src/stock.rs`, and the history entry is in `src/journal.rs`. I also updated the help text and README, and added tests for merging, holds, refusals, dry run and undo.