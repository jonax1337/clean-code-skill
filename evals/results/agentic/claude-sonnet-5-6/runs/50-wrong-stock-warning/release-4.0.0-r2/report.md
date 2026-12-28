Well-stocked teas with partly shipped orders now stay off the list. **The reorder point wasn't the problem, so I left it and the safety days unchanged.**

**Cause:** an open order kept reserving its full quantity, even after some of it had shipped. The shipped bags were subtracted twice, once from the shelf count and again as reserved. For Sencha:

| | On hand | Reserved | Available | Reorder at |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| After | 62 | 12 | 50 | 36 |

**Fix:** in `src/reservations.ts`, only the unshipped part of an order is now reserved, using the same `unshippedLines` rule as the packing list. The check for new orders (`src/promise.ts`) uses the same available figure, so it should also have been refusing stock you actually had.

**Checks:** I added two tests, and both failed before the fix. `npm test` now shows 21 of 21 passing, and `npm run typecheck` is clean.

**The list now:** Earl Grey has dropped off along with Sencha. Two teas are still on it:
- **Rooibos:** 12 available, reorder at 19.
- **Assam:** 26 available, reorder at 30.

**About the safety days:** without them, Assam's reorder point would be 20 instead of 30, so it would drop off the list. Lowering the reorder point would also have hidden Sencha (21 against 24 available), while leaving the count wrong. If Assam's warning still seems too early, that's a question for purchasing, who asked for the extra five days.

If purchasing hasn't placed the Sencha order yet, tell them to hold it. It's worth checking whether they also reordered Earl Grey because of the same error.