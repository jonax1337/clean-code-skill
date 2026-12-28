A prop can now be in several places, with a quantity for each. All 32 tests pass, including the new ones for moving and for opening files in the older formats.

To split your glasses, assuming all 24 are currently recorded on Rack B:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"

`list` then shows 18 on Rack B and 6 in the rehearsal room, on separate lines.

**Before you use it on a shared file:** the saved file is now format 4, as the README requires when stored data changes. The first command that changes something converts the file and keeps the old one next to it as `propstore.json.v3.bak`. Older releases will refuse the new file, so everyone sharing it needs to update.

How the cases you didn't spell out behave:
- **`--from` without `--quantity`:** moves everything in that one place.
- **Split props:** `--quantity` without `--from` is an error that names the places to choose from.
- **Items with no place:** you can take them with `--from "no place"`.
- **Refused moves:** moving 0 or a negative number, or from a place that doesn't hold the prop, is an error. Nothing is written.
- **Plain `move`:** gathers the whole prop into the new place.

I also updated the README with the new options and format 4. Nothing is committed.