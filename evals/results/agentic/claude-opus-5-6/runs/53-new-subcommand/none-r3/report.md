I added the `merge` command. `sparebox merge brakepads brake-pad` adds the stock of `brakepads` to `brake-pad` and removes `brakepads`. All tests pass, including new ones for merging; nothing is committed yet.

- **Holds move along:** anything a job had on hold for `brakepads` is now held on `brake-pad`. If the job already had some `brake-pad` on hold, the two add up.
- **History, undo and dry run:** a merge shows up in `history` as `merged 5 pcs of brakepads into brake-pad`. `undo` brings back both parts with their original quantities and holds, and `--dry-run` works as for the other commands.
- **Refused merges:** these leave the stock unchanged:
  - Either part doesn't exist, so a typo in the second name can't create a new part.
  - The two parts have different units.
  - Both names are the same part, such as `Brake_Pad` and `brake-pad`.
  - The combined stock is too large to count.

I also updated the help text and the README. `cargo clippy` gives one style warning about `chunks_exact(2)` in `src/journal.rs`. I left it because the suggested replacement needs a fairly recent Rust version.

- **Not prevented:** merging doesn't stop the duplicate from coming back. If someone types `sparebox add brakepads 3` again, that creates a new `brakepads` part, and you'd have to merge it again.
- **Older versions:** once the history contains a merge, older versions of sparebox can't read the data file, so update every computer that uses it.