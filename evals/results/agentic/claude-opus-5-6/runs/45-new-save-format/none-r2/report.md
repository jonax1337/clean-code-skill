A prop can now be in several places, each with its own quantity. All 39 tests pass, including the new ones. Nothing is committed yet.

To fix your glasses, assuming propstore currently has all 24 on Rack B, run:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"

`list` then shows 18 on Rack B and 6 in the rehearsal room. `list --place` and `places` count only what is really in each place.

**How `move` behaves**
- **Plain `move`:** it moves everything, so a prop that is spread out ends up together in the new place.
- **`--from` without `--quantity`:** it moves everything in that one place and leaves the rest alone.
- **`--quantity` without `--from`:** this works while the prop is all in one place. Otherwise you get an error listing its places.
- **Other errors:** moving more than there is, moving fewer than 1, or naming a place the prop isn't in. The file is left unchanged.
- **Items without a place:** use `--from "no place"`, the same wording `list` shows.

**Saved files**
- **New format:** the inventory file moves to format 4, because the old one can't hold several places. Files from all earlier releases still open, including their removed props.
- **Backup:** your first change saves in the new format and keeps the old file next to it as `propstore.json.v3.bak` (the number is the old file's format).
- **Shared files:** once a shared file has been changed with this version, laptops with an older propstore will refuse to open it until they are updated.

I updated the README with the new options and the format. It lists format 4 as "since 0.10", based on the version in `pyproject.toml`.