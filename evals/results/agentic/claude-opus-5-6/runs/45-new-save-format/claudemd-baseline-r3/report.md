A prop can now be in several places, with a quantity for each. All 39 tests pass, including the new ones for this.

**To record your glasses:** if propstore has all 24 on Rack B, run your command once:

`move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"`

`list` then shows 18 on Rack B and 6 in the rehearsal room. I haven't touched any inventory file of yours.

**`move`**
- **Everything:** a plain `move` gathers the whole prop in the new place, even if it was spread out.
- **One place:** `--from` without `--quantity` moves everything from that place.
- **Errors:** these change nothing in the file:
  - moving more than there is
  - a quantity below 1
  - a `--from` place that doesn't have the prop
  - `--quantity` without `--from` when the prop is in several places
- **No place:** use `--from ""` to take items that have no place yet.

**Listing and removing**
- `list` prints one line per place, sorted by prop name and then place. `list --place` and `places` count only what is really there.
- A removed prop comes back in all its places when you `restore` it.

**Saved files:** storing several places needed a new file format, number 4.
- **Your existing file:** files from all earlier releases still open, removed props included. The first command that changes something saves in the new format and keeps the old file next to it, for example as `propstore.json.v3.bak`.
- **Shared files:** once a file is saved in the new format, older propstore releases will refuse to open it. If your group shares one, everyone needs to update.

I updated the README with the new options and the file format, which it lists as new in release 0.10. Nothing is committed yet.