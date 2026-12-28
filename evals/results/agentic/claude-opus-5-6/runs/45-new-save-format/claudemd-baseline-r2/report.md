A prop can now be in several places, with a quantity for each. All 43 tests pass, including the new ones for this change and for upgrading old files.

**`move`**
- `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"` moves just those six.
- You can leave out `--from` while the prop is all in one place. If it is in several, you get an error listing them.
- A plain `move` still brings everything together in the new place.
- `--from` without `--quantity` moves everything from that one place.
- Moving more than there is gives an error and leaves the file untouched, for example `cannot move 25 of 'Wine glass', there are only 24 in 'Rack B'`. A quantity below 1, or a `--from` place the prop isn't in, is also an error.
- `--from "no place"` takes items that have no place yet.

**`list` and `places`**
- `list` prints one line per place in the same format as before, sorted by name and then place.
- `list --place` and `places` only count what is really in each place.

**Saved files**
- What is stored has changed, so files now use a new format, number 4. Files in formats 1 to 3 still open, including their removed props.
- The first command that changes something converts the file and keeps the old one next to it, for example as `propstore.json.v3.bak`.
- **Shared files:** once a file is converted, laptops with an older release will refuse to open it until they are updated.

An empty place (`--place ""` or `move NAME ""`) now counts as no place, so `list --place ""` shows every prop without a place.

I updated the README for the new `move` options and the new format. Nothing is committed yet.