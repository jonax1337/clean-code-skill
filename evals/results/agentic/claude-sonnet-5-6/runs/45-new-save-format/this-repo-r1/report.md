A prop can now be in several places, with a quantity for each. All 36 tests pass, including the new ones for moving, the errors and opening older files.

For your glasses, if propstore currently has all 24 on Rack B:

```
python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"
```

`list` then shows:

```
  18  Wine glass  [Rack B]
   6  Wine glass  [Rehearsal room]
```

**Update everyone's laptop if you share the file.** This needed a new file format (4). The first change saves in that format, and older releases then refuse to open the file. The old version is kept next to it, for example as `propstore.json.v3.bak`. I tried this with a file written by the previous code: it upgraded, left the backup, and the old code refused the new file.

**How `move` behaves where you didn't say:**
- `--from` without `--quantity` moves everything that is in that place.
- If the prop is in several places, `--quantity` without `--from` is an error that lists those places.
- A quantity of 0 or less is an error, as is a `--from` place that doesn't have the prop. A failed move leaves the file untouched.
- `--from "no place"` picks the items that have no place, so you can still move them once the rest are somewhere else.

I also updated the README's command and format tables. I listed format 4 as arriving in 0.10, based on the version in `pyproject.toml`. Nothing is committed.