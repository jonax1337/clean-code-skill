A prop can now be in several places, with a quantity for each. `python -m pytest` gives 38 passed.

**For your glasses**, if they're currently all recorded on Rack B:

```
python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"
python -m propstore list
    18  Wine glass  [Rack B]
     6  Wine glass  [Rehearsal room]
```

**How `move` behaves**
- With no options it moves everything, from every place.
- `--quantity` without `--from` works while the prop is all in one place. Otherwise the error names the places to choose from.
- `--from` without `--quantity` moves everything in that one place.
- Moving more than is there, fewer than 1, or from a place that has none is an error, and the file isn't changed.
- `--from "no place"` takes items that don't have a place yet.

**Before you use it on your real file:** storing several places needed a new file format (4).
- Your existing file still opens. The first command that changes it saves it in format 4 and keeps the old one next to it, for example `propstore.json.v3.bak`.
- After that, older releases will refuse the file, so anyone sharing it needs this version too.

I also added tests that open files in formats 1, 2 and 3, and updated the README's commands and format table. It lists format 4 as release 0.10, going by the version in `pyproject.toml`.

`add` still takes a single place, so to split a new prop, add it and then `move` some of it.