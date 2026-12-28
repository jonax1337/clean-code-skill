I've added `sparebox merge <part> <into>`, and all tests pass, including new ones for merging. I haven't committed anything.

`sparebox merge brakepads brake-pad` adds the `brakepads` stock to `brake-pad`, removes `brakepads`, and prints, for example, `merged 5 pcs of brakepads into brake-pad`.

- **Holds:** anything on hold for `brakepads` moves to `brake-pad`. If a job has both on hold, the amounts are added together.
- **Undo, history and `--dry-run`:** these work as for the other commands. `undo` brings `brakepads` back with its own stock and holds.
- **Refused merges:** nothing changes if the two parts have different units, either part doesn't exist, or both names are the same part (such as `brake-pad` and `Brake_Pad`).

Two things to know:
- **Old name isn't remembered:** if someone types `add brakepads 3` after the merge, `brakepads` is created again and you'd need to merge again.
- **Older versions:** once a merge is in the history, an older sparebox can't read that data file. If you run it on several computers, update them all first.

I also updated the README and the help text. The main change is in `src/stock.rs`.