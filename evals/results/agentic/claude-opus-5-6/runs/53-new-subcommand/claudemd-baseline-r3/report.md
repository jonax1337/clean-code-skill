`sparebox merge brakepads brake-pad` now works: the stock is counted together under `brake-pad`, and `brakepads` is gone. All tests pass with `cargo test`, including the new ones for this command. I haven't run it on your real data file, and nothing is committed.

- **Holds move too:** whatever jobs had on hold of `brakepads` is now on hold of `brake-pad`. If a job had both on hold, the amounts add up.
- **Undo and dry run:** the merge shows up in `history`, `undo` brings back both parts with their original stock and holds, and `--dry-run` only shows what would happen.
- **When it refuses:** nothing changes if either part doesn't exist, if the units differ (such as metres and pieces), if the total is too large to count, or if both names are the same part (`Brake_Pad` and `brake-pad`).

The new command is also in the README and the help text.

- **It doesn't prevent new duplicates:** the old name isn't remembered, so if someone types `add brakepads 3` later, that part is created again and you'd need to merge it again.
- **Older versions:** once a merge is in the history, an older `sparebox` can't read that data file. If you use it on more than one computer, update them all first.