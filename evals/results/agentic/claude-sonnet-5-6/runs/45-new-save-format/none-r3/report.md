A prop can now be in several places, each with its own quantity, and your `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"` moves just those six. All 28 tests pass, including new ones for partial moves, refused moves and opening files in formats 1–3. I haven't run anything against your real inventory file, and nothing is committed.

If propstore currently has all 24 glasses on Rack B, run that command once and `list` will show:

```
  18  Wine glass  [Rack B]
   6  Wine glass  [Rehearsal room]
```

If it has them all in the rehearsal room instead, move 18 the other way.

**Before you update:** this changes the file format to 4. The first command that changes something converts the file and keeps the old one next to it (e.g. `propstore.json.v3.bak`). After that, **older releases will refuse to open the file**, so everyone sharing it needs to update.

Choices I made where you didn't say:
- **`--from` without `--quantity`** moves everything in that one place.
- **Quantity without `--from`:** if the prop is in several places, you get an error that lists them.
- **Props with no place:** `--from "no place"` moves some of those.
- **Empty places:** once you move the last one out of a place, that place no longer shows for the prop. A prop with quantity 0 still shows its place, as before.
- **Blank place names:** `""` is now treated the same as no place, so you don't get two `no place` lines.

`remove` and `restore` still act on the whole prop, and restoring brings back the split across places. I also updated the README with the new options and format 4.