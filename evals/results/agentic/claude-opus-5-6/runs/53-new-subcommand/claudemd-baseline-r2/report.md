`sparebox merge brakepads brake-pad` now adds the `brakepads` stock to `brake-pad` and removes `brakepads`. All tests pass with `cargo test`, including the new ones for this command. I haven't run it on your real data file, and nothing is committed.

- **Holds:** anything on hold for a job moves over too. If a job has holds on both parts, they are added together.
- **Undo, history and dry run:** a merge shows up in the history, and `undo` restores both parts and their holds exactly. `--dry-run merge …` only prints what it would do.
- **Refused merges:** nothing changes if:
  - either part doesn't exist, so a typo in the second name can't create a new part
  - the two parts have different units
  - both names are the same part
  - the total would be too large to count

I also added `merge` to the help text and the README.

- **It can happen again:** merging doesn't remember the old spelling. If someone later types `add brakepads 3`, that creates a new `brakepads` part, and you'd need to merge again.
- **Update every copy:** older versions of sparebox can't read a data file with a merge in its history, so update any other copy that uses the same file.