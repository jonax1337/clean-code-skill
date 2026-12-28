`sparebox merge brakepads brake-pad` now folds the first part into the second: the stock is counted together and `brakepads` is gone. `cargo test` passes (18 tests, 5 of them new) and clippy gives no warnings. I also tried your example with the built program on a temporary data file, not on your real one.

- **Holds:** these move along. If a job has both parts on hold, the amounts add up.
- **Undo, history and `--dry-run`:** these work as for the other commands. Undo brings `brakepads` back with its own stock and holds.
- **Refused merges:** nothing changes if one of the parts doesn't exist, the units differ (metres into pieces), the total is too large to count, or both names are the same part (`Brake_Pad` into `brake-pad`).

**Good to know:**
- **Old entries:** the history still shows them under `brakepads`, followed by `merged 5 pcs of brakepads into brake-pad`.
- **Older versions:** a merge adds a new kind of history line to `sparebox.txt`. An older sparebox can't read the file once it contains one, so update every computer that uses it.
- **Typing `brakepads` again:** `merge` cleans up duplicates but doesn't prevent them. `add brakepads 3` would create the part again.

The core of the change is `Stock::merge` in `src/stock.rs`. I also updated the README and the help text. Nothing is committed yet.