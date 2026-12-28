A prop can now be in several places, with a quantity for each. After your `move` command, `list` shows 18 wine glasses on Rack B and 6 in the rehearsal room. `python -m pytest` gives 40 passed, 21 of them new; there's no linter or type checker installed here, so I ran neither.

**Moving**
- **`--quantity N --from PLACE`** moves just those. They are added to any already at the destination, and a place that runs empty disappears from the lists.
- **Without `--from`**, a prop that is in several places gives an error naming those places.
- **More than there is** gives an error and leaves the file untouched, for example `cannot move 25 of 'Wine glass', there are only 24 in 'Rack B'`. A quantity below 1 is refused too.

**Choices to check**
- A plain `move` of a prop in several places gathers all of it at the new place. I took that from your "still moves everything".
- `--from PLACE` without `--quantity` moves everything from that place.
- `--from "no place"` takes from the ones that have no place yet.

**Listing:** `list` prints one line per place in the current format, sorted by name and then place. `list --place` and `places` count only what is really there.

**Saved files**
- **New format:** the inventory file is now format 4, as your README requires for any change to what is stored. Laptops still on an older release will refuse the file once this version has saved it, so update them together.
- **Old files:** formats 1 to 3 still open, including tags and removed props. The first change keeps a copy of the old file, such as `propstore.json.v3.bak`. There were no tests for opening old files, so I added some for all three formats.

I updated the README for the new options and the format, which I listed as "since 0.10" from the version in `pyproject.toml`. Nothing is committed yet.