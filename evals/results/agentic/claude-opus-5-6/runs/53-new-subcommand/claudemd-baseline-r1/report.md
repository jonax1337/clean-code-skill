I added `sparebox merge <part> <into>`, and all 18 tests pass with `cargo test`. With 5 `brakepads` and 12 `brake-pad`, `sparebox merge brakepads brake-pad` leaves you with 17 `brake-pad`, and `brakepads` is gone.

- **Holds:** anything jobs had on hold moves to the second part. If a job had both parts on hold, the amounts are added up.
- **Undo, history and dry run:** a merge shows up in the history. `undo` brings back both parts with their original stock and holds. `--dry-run` works too.
- **Refused merges:** nothing changes if either part doesn't exist, the units differ (such as metres and pieces), or the total is too large to count. Merging a part into itself, including `Brake_Pad` into `brake-pad`, counts as a typing mistake (exit code 2).

**Things to know:**
- **Can come back:** `merge` cleans up a duplicate but doesn't remember the old spelling. If someone types `add brakepads 3` later, that creates `brakepads` again and you'd have to merge again.
- **Older versions:** once a merge is in the history, older versions of sparebox can't read the data file, so update every copy that uses it.

The main change is in `src/stock.rs`. I added tests for the merge, holds, undo and refused cases, and updated the README and help text. Nothing is committed yet.