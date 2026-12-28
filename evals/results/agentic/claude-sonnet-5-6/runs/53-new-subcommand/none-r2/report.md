I added the `merge` command. `cargo test` passes, including new tests for merging, undoing a merge and the refused cases.

```console
$ sparebox merge brakepads brake-pad
merged brakepads into brake-pad, moving 5 pcs
```

(The 5 is just an example quantity.)

- **Stock and holds:** both move to `brake-pad`, and `brakepads` is removed. If one job had both parts on hold, the two holds are added together.
- **Undo:** `sparebox undo` brings `brakepads` back with its own stock and holds. `--dry-run` works too.
- **Refused merges:** nothing changes if either part doesn't exist, if their units differ (e.g. `m` and `pcs`), or if both names are really the same part (`brake_pad` and `brake-pad`). Requiring both to exist means a typo in the second name can't silently rename your stock.
- **History:** older entries still say `brakepads`, since that's what was typed at the time.

This doesn't stop the duplicate from coming back: `sparebox add brakepads 1` after the merge will create it again. If that keeps happening, `add` could require an explicit flag to create a new part, or you could have aliases so `brakepads` always means `brake-pad`.

I only changed the code, not your stock data, so rebuild or reinstall `sparebox` on the workshop computer and then run the merge there. The changes aren't committed.