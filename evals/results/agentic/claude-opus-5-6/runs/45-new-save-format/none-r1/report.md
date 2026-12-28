A prop can now be in several places, each with its own quantity, and your `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"` moves just those six. All 37 tests pass, including new ones for this.

**`move`**
- A plain `move` still moves everything, gathering the prop from all its places.
- `--quantity` without `--from` works while the prop is all in one place. Otherwise you get an error listing the places it is in.
- `--from` without `--quantity` moves everything from that place.
- Moving more than there is, fewer than 1, or from a place the prop isn't in is an error, and nothing changes.
- Items without a place can be moved with `--from "no place"`.

**`list` and `places`**
- `list` prints one line per place, sorted by name and then place, in the format it had.
- `list --place` and `places` count only what is really in each place.
- A place drops off the list once its last item moves out. A prop with quantity 0, still to be bought, keeps its place as before.

**Saved files**
- What is stored has changed, so files now use format 4, following the rule in your README.
- Files in formats 1 to 3 still open with everything in them, including removed props.
- The first command that changes something keeps the old file next to the new one, for example as `propstore.json.v3.bak`.
- Once a shared file has been saved this way, laptops with an older release will refuse to open it until they are updated.

I listed format 4 in the README as "since 0.10", based on the version in `pyproject.toml`, and documented the new `move` options there. Nothing is committed yet.

Your own inventory file isn't in this repo, so the glasses still need splitting. If all 24 are recorded on Rack B, the command above does it.