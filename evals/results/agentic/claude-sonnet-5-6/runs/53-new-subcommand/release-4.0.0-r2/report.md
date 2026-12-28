I added `sparebox merge <from> <into>`, and `cargo test` passes (17 tests, including the new ones).

For your case, run `sparebox merge brakepads brake-pad`, or put `--dry-run` in front to preview it:

- The stock of `brakepads` is added to `brake-pad`, and `brakepads` disappears from the list.
- Holds move across too. If a job had both parts on hold, the two amounts are added together.
- It shows up in `history`, and `undo` splits the two parts again, holds included.

It refuses, and changes nothing, in these cases:

- **Either part doesn't exist:** so a typo in the target can't silently rename a part.
- **The units differ:** for example `m` and `pcs`.
- **Both names are the same part:** for example `merge brake-pad Brake_Pad`, which could otherwise wipe out its stock.

I also updated the help text and README.

`merge` doesn't remember the old spelling, so if someone types `add brakepads 3` later, it creates that part again. If that keeps happening, I could make merged names point to the surviving part, or have `add` warn before creating a new part.