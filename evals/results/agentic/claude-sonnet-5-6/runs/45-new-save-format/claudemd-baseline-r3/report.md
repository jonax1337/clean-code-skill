A prop can now be in several places, with a quantity for each, and your `move` command works as you wrote it. `python -m pytest` passes all 34 tests after the last edit.

- **Listing:** `list` prints one line per prop and place, sorted by name and then place. `list --place` and `places` count only what is in that place.
- **Errors:** you get an error, and nothing is saved, if you move more than there is, move fewer than 1, name a `--from` place that has none of the prop, or leave out `--from` when the prop is split.

**Before you roll this out:** the saved file needs a new format (4). The first command that changes something converts the file and keeps the old one next to it (`propstore.json.v3.bak` for your current format). Older releases will then refuse to open the converted file, so everyone sharing it needs to update.

Files in formats 1, 2 and 3 still open, including removed props, and there's a test for each. The format 2 upgrade needed a small fix, or the new number would have made it skip the last conversion step.

Choices I made that you didn't specify:
- A plain `move` on a split prop gathers all of it into the new place.
- `--from` without `--quantity` moves everything in that one place.
- `--from "no place"` picks items that have no place, so a prop split that way can still be moved.

I also updated the README with the new command options and format 4, listed as release 0.10 to match `pyproject.toml`.