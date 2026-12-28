Sencha is off the warning list. The cause wasn't the reorder point: bags that had already shipped on a still-open order were also still counted as reserved, so they were subtracted twice.

For Sencha, there are 62 bags on the shelf, matching your count. ORD-2071 ordered 38 and 26 have shipped, so only 12 should be reserved. The warning reserved all 38 and showed 24 available instead of 50, against a reorder point of 36.

The fix is in `src/reservations.ts`, which now reserves only what is still to be shipped. I added two tests to `test/availability.test.ts`, covering a part shipment, the same tea on two lines, and shipping more than ordered. All 21 tests and the typecheck pass.

`npm run warnings` on the current data now lists only:

| Tea | Available | Reorder at |
|---|---|---|
| Rooibos | 12 | 19 |
| Assam | 26 | 30 |

- **Earl Grey:** it also dropped off, for the same reason. If purchasing has already acted on this morning's list, check any Sencha or Earl Grey reorder.
- **New orders:** the check in `src/promise.ts` uses the same available number, so it could also have reported shortages that didn't exist.
- **Safety days:** I left them as they are. Assam is on the list only because of them (without them its reorder point would be 20), while Rooibos would be listed either way. If that margin is more than purchasing wants, that's a separate decision.

I haven't committed the change.