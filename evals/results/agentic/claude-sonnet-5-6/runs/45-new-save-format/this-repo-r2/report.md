A prop can now be in several places, each with its own quantity, and your `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"` command works. All 38 tests pass with `python -m pytest`.

**How it behaves**
- `list` prints one line per place, and `list --place` and `places` count only what's there.
- You can leave out `--from` while the prop is all in one place. Otherwise you get an error naming the places.
- A plain `move` gathers everything from all places into the new one.
- Moving more than is in the source place, fewer than 1, or from a place that has none is an error, and nothing is saved.

**Choices I made that you might change**
- `--from` without `--quantity` moves everything in that one place.
- `--from "no place"` picks the items that have no place, so they can still be moved separately after a split.
- `add` still takes one place. To spread a new prop out, add it and then move some.

**Saved files**
This needed a new file format, 4. Older files still open, and the first change keeps a backup such as `propstore.json.v3.bak`. After that, **laptops on the old release will refuse the shared file**, so everyone who uses it needs to update.

I added tests for opening format 1, 2 and 3 files and ran them before the change. The only failure then was the format 3 backup check, as expected, because format 3 was still current. I also fixed an upgrade step that would have labelled format 2 files as format 4 without converting them.

**Noticed and left alone:** `list --place "no place"` shows nothing for props without a place, as before.

If propstore still has all 24 glasses on Rack B, running your command once after updating will record the 6 in the rehearsal room.