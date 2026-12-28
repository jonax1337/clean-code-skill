A prop can now be in several places, with a quantity in each. After your `move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"`, `list` prints:

```
  18  Wine glass  [Rack B]
   6  Wine glass  [Rehearsal room]
```

`list --place` and `places` count only what is in each place. `remove` and `restore` still act on the whole prop, and it comes back in all its places.

**Errors:** nothing is changed or saved if you:
- move more than the source place has
- move fewer than 1
- take from a place that has none of that prop
- leave out `--from` with a `--quantity` when the prop is in several places

**Saved files:** this needed a new file format, number 4.
- Files from all earlier releases still open.
- The first command that changes something keeps the old file as `propstore.json.v3.bak`.
- Laptops with an older propstore will refuse the shared file until they are updated.

**Tests:** `python -m pytest` gives 42 passed. The new command-line tests fail on the old code. The new inventory and storage tests can't be imported there, so I broke the new code in four places instead, and tests failed each time. The README is updated.

**Choices your request left open:**
- **Plain `move`:** with neither option, it gathers the prop from all its places into the new one.
- **`--from` without `--quantity`:** it moves everything in that place and leaves the rest.
- **Props without a place:** `--from "no place"` takes from the ones that have no place yet.

**Left alone:** `list --place "no place"` still finds nothing for props without a place, as before, even though `list` and `places` show that label.

Nothing is committed yet.