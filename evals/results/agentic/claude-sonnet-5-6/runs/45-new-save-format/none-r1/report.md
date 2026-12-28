A prop can now be in several places with a quantity for each, and your `move` command works as you wrote it. All 28 tests pass, including the new ones.

For the glasses, if they're currently all recorded on Rack B:

```
python -m propstore move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"
```

`list` then shows 18 on Rack B and 6 in the rehearsal room, and `list --place` and `places` count only what is in each.

**Before you use it on a shared file:** storing several places needed a new file format (4). The first command that changes the file converts it and keeps the old one beside it (`propstore.json.v3.bak` for a current file). After that, laptops on an older release will refuse to open it, so everyone sharing it needs to update.

Files in formats 1–3, including removed props, are converted on opening. I also added the format to the table in the README, as release 0.10.

Choices I made where you didn't say:
- **`--from` without `--quantity`:** it moves everything that is in that place.
- **`--quantity` without `--from`:** if the prop is in several places, this is an error, even if the number would only fit one of them.
- **Props with no place:** after a partial move, some can be left under `no place`, so `--from "no place"` moves those.
- **Other errors:** moving fewer than 1, or from a place that doesn't hold the prop, is refused, and the file is left unchanged.

Nothing is committed yet.