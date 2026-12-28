A prop can now be in several places, each with its own quantity, and `move` takes `--quantity` and `--from` the way you described. All 40 tests pass, including the new ones for this. Nothing is committed yet.

For your glasses, run:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"

If the file has all 24 on Rack B, `list` then shows:

      18  Wine glass  [Rack B]
       6  Wine glass  [Rehearsal room]

**How `move` behaves in the cases you didn't spell out:**
- **Plain `move` on a split prop:** it gathers everything from all its places into the new one.
- **`--from` without `--quantity`:** it moves everything from that place and leaves the rest where it is.
- **`--quantity` without `--from` on a split prop:** this is an error that lists the places to choose from.
- **Impossible moves:** moving too many, moving zero or fewer, or naming a place the prop isn't in is an error, and the file is left alone.
- **Merging and emptying:** moving to a place that already has some adds to them. A place you empty disappears from the prop.
- **Items without a place:** use `--from "no place"` to move only those.

**Saved files:** what is stored has changed, so this is now format 4, following the rule in your README.
- Files from all earlier releases still open, including their removed props.
- The first command that changes something keeps the old file as a backup, such as `propstore.json.v3.bak`.
- Once a shared file has been saved in the new format, laptops with an older propstore will refuse to open it until they are updated.

I also updated the README with the new `move` options and the new format. It lists format 4 as starting with release 0.10, based on the version in `pyproject.toml`.