Sencha is off the warning list now. The cause wasn't the reorder point: bags that had already shipped on open orders were still counted as reserved, so they were subtracted twice.

For Sencha, 62 bags are on the shelf and 12 are still owed on ORD-2071, leaving 50 available against a reorder point of 36. The warning had been reserving all 38 bags on the order and showing 24.

The fix is in `src/reservations.ts`, which now reserves only what hasn't shipped, using the same calculation as the packing list. I added a test that failed before the fix (36 instead of 62 in its example). All 20 tests and the type check pass.

`npm run warnings` now shows:

| Tea | Available | Reorder at | On the list |
|---|---|---|---|
| Rooibos | 12 | 19 | yes |
| Assam | 26 | 30 | yes |
| Sencha | 50 | 36 | no longer |
| Earl Grey | 64 | 48 | no longer |

- **Earlier orders:** if purchasing has already acted on this morning's list, check Earl Grey as well as Sencha.
- **New orders:** the check in `src/promise.ts` uses the same available figure, so it was also turning away stock you had. This fixes that too.
- **Safety days:** I left them at five. Assam is on the list partly because of them (without them its reorder point would be 20), but that is the rule purchasing asked for.

I haven't committed the change.