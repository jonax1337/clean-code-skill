A prop can now be in several places, each with its own quantity, and all 36 tests pass with `python -m pytest`.

For your glasses, if they're currently recorded as 24 on Rack B:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"

`list` then shows 18 on Rack B and 6 in the rehearsal room, one line each, and `list --place` and `places` count only what's in each place. Moving more than a place holds is an error, and the file isn't changed.

**Before you use it on the shared file:** this needs a new file format (4). The first command that changes the file saves it that way, and laptops with an older release will then refuse to open it, so update them all together. The old file is kept next to it, for example as `propstore.json.v3.bak`. Files in formats 1–3 still open, and I added a test for each.

Choices I made that you didn't specify:
- `--from` without `--quantity` moves everything in that place.
- `--quantity` without `--from`, on a prop that's in several places, is an error that lists the places.
- `--from "no place"` takes items that have no place recorded.
- A place emptied by a partial move is dropped from the prop.
- `--quantity` has to be at least 1.

I also updated the README with the new options and format.