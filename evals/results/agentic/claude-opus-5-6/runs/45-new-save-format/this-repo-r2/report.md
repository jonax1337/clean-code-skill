A prop can now be in several places, with a quantity for each. All 40 tests pass, and the new ones fail against the old code. Nothing is committed yet.

To split your glasses, run `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"`. `list` then shows:

```
  18  Wine glass  [Rack B]
   6  Wine glass  [Rehearsal room]
```

`list --place` and `places` count only what is really in each place. `restore` brings a removed prop back in all its places.

**The first change upgrades the file:** the inventory is now saved in a new format, 4. As the README promises, files in formats 1 to 3 still open, removed props included. The first command that changes something keeps the old file as `propstore.json.v3.bak`. Older propstore releases will refuse the upgraded file, so everyone who shares it needs to update.

**Errors:** these moves are refused and leave the file untouched:
- moving more than there is: `cannot move 19 of 'Wine glass', 'Rack B' has only 18`
- a quantity below 1
- a `--from` place that has none of the prop
- `--quantity` without `--from` when the prop is in several places; the message lists them

**Cases you didn't spell out:**
- A plain `move` of a prop in several places gathers all of it in the new place.
- `--from` without `--quantity` moves everything in that place.
- A place disappears from the prop's list once its last item has moved out.
- To move items listed under `no place`, use `--from=` with nothing after it.
- An empty place name (`--place ""`) now always means no place. Before, it was stored separately from having no place, though `list` showed both the same way.

I updated the README's command and format tables. `add` still takes only one place, so you split a prop with `move` afterwards.