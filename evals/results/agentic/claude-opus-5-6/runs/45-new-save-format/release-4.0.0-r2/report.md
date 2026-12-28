A prop can now be in several places, with a quantity for each. `python -m pytest` gives 42 passed (19 existing, 23 new), and your example works from the command line:

```
  18  Wine glass  [Rack B]
   6  Wine glass  [Rehearsal room]
```

**How `move` works**
- **Plain `move`:** still moves everything, and gathers a split prop back into one place.
- **`--quantity` without `--from`:** works while the prop is all in one place. Otherwise you get an error that lists the places it is in.
- **`--from` without `--quantity`:** you didn't specify this one; it moves everything that is in that place.
- **Errors:** moving more than there is, fewer than 1, or from a place that has none of the prop is refused, and the file stays as it was.
- **Props without a place:** `--from "no place"` takes items from those, so they can be split too.

`list` sorts by name, then by place. `list --place` and `places` count only what is really in each place. `remove` still takes out the whole prop, and `restore` brings it back with the same split.

**Saved files:** storing several places needed a new file format, number 4.
- Files in formats 1 to 3 still open with everything in them, including removed props.
- The first command that changes something saves in format 4 and keeps the old file next to it, for example as `propstore.json.v3.bak`.
- Laptops with an older release will refuse the new file, so **everyone sharing a file should update together**.

I listed format 4 in the README under release 0.10, going by the version in `pyproject.toml`, and updated the command descriptions there. Nothing is committed yet.

To enter your current situation, assuming all 24 are recorded on Rack B now:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6