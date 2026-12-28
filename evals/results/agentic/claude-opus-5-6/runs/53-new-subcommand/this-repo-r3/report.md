`sparebox merge brakepads brake-pad` now works. It adds the first part's stock to the second and removes `brakepads` from the list:

```
merged 3 pcs of brakepads into brake-pad
brake-pad               15 pcs  (2 held)
```

All tests pass, `cargo clippy` is clean, and I also ran your example with the built program. I added 10 tests for the new behaviour, but didn't check that they fail with the merge code deliberately broken.

**How it behaves**
- **Holds move along.** If a job has both parts on hold, the two quantities are added up.
- **It works with `history`, `undo` and `--dry-run`.** Undo brings back both parts with their own stock and holds. For that, the data file gets a new kind of history line, `done merge …`; existing files still load.
- **Older history lines keep the old name.** "added 3 pcs of brakepads" stays, because that is what was typed at the time.

**What it refuses, leaving the stock unchanged**
- **Different units:** pieces can't be merged into metres, as with `add`.
- **Unknown parts:** the second part has to exist too, so a typo there doesn't create a third spelling. This also means `merge` can't be used to rename a part.
- **A part into itself:** `merge Brake_Pad brake-pad` is refused because both are the same name. It counts as typed wrong (exit code 2).
- **Too large a total:** a sum that is more than the program can count.

The help text and README cover the new command.

Merging cleans up a duplicate but doesn't prevent the next one: `sparebox add brakepads 5` will create `brakepads` again. If that keeps happening, `merge` could remember the old name as an alias, or `add` could warn when a new name differs from an existing one only by dashes or a plural "s". Do you want either of those?