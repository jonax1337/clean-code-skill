A prop can now be in several places, with a quantity for each, and your `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"` moves just those six. All 33 tests pass with `python -m pytest`, including new ones for partial moves, rejected moves and opening format 1, 2 and 3 files. Nothing is committed.

**How it behaves**
- A plain `move` still gathers everything into one place.
- `--from` without `--quantity` moves all that is in that place.
- Moving more than there is, moving fewer than 1, naming a place that doesn't hold the prop, or leaving out `--from` when the prop is split gives an error and leaves the file unchanged.
- `--from "no place"` picks out items that have no place.
- `list` sorts by name, then place. `remove` and `restore` still act on the whole prop, including how it was split.

**Your saved file**
- The new layout is file format 4. The first change you make converts your file and keeps the original next to it, as `propstore.json.v3.bak` if it was format 3.
- Once converted, older releases will refuse to open it, so anyone sharing the file needs to update too.
- I also fixed a problem in the upgrade code that would have broken opening format 2 files after this change.

To split your glasses, check with `list` that all 24 are on Rack B, then run your `move` command. If they aren't recorded that way yet, `move "Wine glass" "Rack B"` first puts them all there.