I fixed it: Sencha is off the warning list. The reorder point wasn't the problem, so I left it and the safety days alone.

**Cause:** open orders reserved their full ordered quantity, even for bags that had already shipped. Those bags had also left the shelf count, so they were subtracted twice. For Sencha:

| | On the shelf | Reserved | Available | Reorder at |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| After | 62 | 12 (38 ordered − 26 shipped) | 50 | 36 |

**Fix:** `src/reservations.ts` now reserves only what still has to be shipped, using the same `unshippedLines` function as the packing list. I added a test in `test/availability.test.ts`. It failed before the fix (36 instead of 40), and now all 20 tests and the type check pass.

**Today's list** (`npm run warnings`):
- **Off the list:** Sencha, and also Earl Grey, which was affected the same way. If purchasing has already acted on this morning's list, check both orders.
- **Still on it:** Rooibos (12 available, reorder at 19) and Assam (26 available, reorder at 30). Assam has 41 on the shelf, but 15 are still reserved for ORD-2071.

The check for new orders (`src/promise.ts`) uses the same available stock, so it was also understating what you could sell on part-shipped orders. This fix corrects that too.

If the list still feels too long, the five safety days are a purchasing decision you could revisit with them. Sencha would have been wrongly listed even without them, since its reorder point would have been 21 and it showed 24 available only because of this bug (without the safety days, it would not have been listed at 24).