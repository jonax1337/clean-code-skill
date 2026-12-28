A prop can now be in several places, each with its own quantity. `python -m pytest` shows 36 passed, up from 19 before the change.

To record your glasses, assuming all 24 are currently listed on Rack B:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"

`list` then shows:

      18  Wine glass  [Rack B]
       6  Wine glass  [Rehearsal room]

**How `move` behaves**
- A plain `move` gathers everything, from all places, into the new one.
- `--quantity` without `--from` works only if the prop is all in one place. Otherwise the error names the places it's in.
- Moving more than is there, moving less than 1, or naming a place that has none of the prop is an error, and the file isn't changed.
- `--from` without `--quantity` moves all that is in that place.
- `--from "no place"` picks the items that have no place.

**Before you use it on a shared file:** the saved file is now format 4. The first command that changes something converts it and keeps the old one as `propstore.json.v3.bak` (if it was format 3). After that, older releases will refuse to open it, so everyone sharing the file needs the new version.

Files from formats 1 to 3 still open, including removed props, and the new tests cover this. To make that work I also fixed the format 2 upgrade step, which would have skipped the new conversion. I updated the README with the new options and format.

Nothing is committed yet.