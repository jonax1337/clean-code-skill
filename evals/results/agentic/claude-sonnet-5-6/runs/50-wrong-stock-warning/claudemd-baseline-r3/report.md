Fixed: Sencha is off the low stock list. The cause wasn't the reorder point. Open orders that had partly shipped were still reserving their full quantity, so bags that had already left were subtracted twice.

For Sencha, the ledger has 62 bags on hand. Harbour Hotel ordered 38 and has received 26, so only 12 should be reserved. That leaves 50 available against a reorder point of 36, but the warning showed 24.

The fix is in `src/reservations.ts`, which now reserves only what hasn't shipped yet. I left the reorder point and safety days unchanged.

`npm run warnings` on the current data now shows:

| Tea | Available | Reorder at | On the list |
|---|---|---|---|
| Sencha | 50 (was 24) | 36 | no longer |
| Earl Grey | 64 (was 40) | 48 | no longer |
| Rooibos | 12 | 19 | still |
| Assam | 26 | 30 | still |

If purchasing has already acted on this morning's list, check any Earl Grey order as well as the Sencha one.

The check for new orders (`src/promise.ts`) uses the same available figure, so it was also understating what you could sell on these teas.

I added two tests, for a partly shipped order and for a tea listed twice with extra bags shipped. All 21 tests pass and the typecheck is clean.