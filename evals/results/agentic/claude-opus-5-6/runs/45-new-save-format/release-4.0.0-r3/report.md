A prop can now be in several places, with a quantity for each. All 41 tests pass (`python -m pytest`). I also ran your wine glass example on a throwaway inventory file, and `list` then gave:

```
  18  Wine glass  [Rack B]
   6  Wine glass  [Rehearsal room]
```

**How `move` works now**
- With `--quantity`, it moves just that many. If the prop is in several places and you leave out `--from`, you get an error listing those places.
- With `--from` but no `--quantity`, it moves everything in that place.
- A plain `move` still moves everything, so it gathers a split prop into one place.
- Moving more than there is, or fewer than 1, is an error and changes nothing.
- Items without a place can be moved with `--from "no place"`, matching what `list` shows.

A place disappears from the list once its last item has moved. Props with quantity 0 that still have to be bought keep their place. `list --place` and `places` count only what is really in each place, and `restore` brings a prop back to all its places.

**Update propstore on every laptop that shares the file.** Storing several places needed a new file format (4):
- **Older files:** formats 1 to 3 still open with everything in them, including removed props.
- **Backup:** the first command that changes something saves the file in format 4 and keeps the old one next to it, for example as `propstore.json.v3.bak`.
- **Older releases:** they will refuse the new file rather than damage it.

I added tests for the new moves, the reports, opening each older format and the backup, and updated the README. It lists format 4 as "since 0.10", based on the version in `pyproject.toml`. Nothing is committed yet.