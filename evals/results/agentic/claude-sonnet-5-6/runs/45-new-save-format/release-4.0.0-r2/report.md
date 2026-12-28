A prop can now be in several places, with a quantity for each, and your `move` command works as you described. `python -m pytest` shows 34 passed, up from 19 before the change. No linter or type checker is set up in `pyproject.toml`, so I didn't run one.

For the glasses, if they're all recorded on Rack B now:

    python -m propstore move "Wine glass" "Rehearsal room" --quantity 6

`list` then shows 18 on Rack B and 6 in the rehearsal room, each on its own line.

**Before you use it on a shared file:** the saved file moves to a new format, 4. The first command that changes something converts it and keeps the old one next to it (`propstore.json.v3.bak` if it was format 3). Older releases will refuse the new file, so everyone sharing it needs to update. `list`, `places` and `removed` still don't write anything.

Choices I made where you didn't say, so check they suit you:
- **`--from` without `--quantity`** moves everything in that one place.
- **Props without a place:** if some of a prop has a place and some doesn't, you can pick the latter with `--from "no place"`.
- **Invalid moves:** a quantity of zero or less, or a `--from` place that has none of the prop, is an error, as is moving too many. The file is left unchanged.
- **Removing and restoring** still apply to the whole prop, and a restored prop keeps its split across places.

I also updated the README, and added tests for the new moves and for opening files in formats 1, 2 and 3.