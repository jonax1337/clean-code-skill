I added `sparebox merge <from> <into>`. `sparebox merge brakepads brake-pad` moves the stock into `brake-pad` and removes `brakepads`. `cargo test` passes, including the new tests for merging, refused merges, dry run and undo. I didn't run it against your real data file, so try `sparebox --dry-run merge brakepads brake-pad` there first.

- **Holds:** anything on hold for `brakepads` moves to `brake-pad`. If a job had both on hold, the two amounts are added together.
- **Undo:** `sparebox undo` brings both parts and their holds back as they were.
- **Refused merges:** nothing changes if either part doesn't exist, the units differ (say `m` and `pcs`), both spellings mean the same part, or the total would be too large to count.
- **History:** older entries still say `brakepads`, followed by a line recording the merge.

I also updated the help text and README. Nothing is committed.

`merge` cleans up the current duplicate but doesn't stop a new one: if someone types `add brakepads 3` later, the part is created again. If that keeps happening, `merge` could also remember the old spelling as an alias for the new one.