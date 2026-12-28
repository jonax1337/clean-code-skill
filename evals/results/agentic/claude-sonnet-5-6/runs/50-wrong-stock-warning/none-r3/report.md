I fixed it: Sencha is off the warning list. The reorder point wasn't the problem, so I left the safety days as they are.

**Cause:** reserved stock counted every line of an open order in full, including bags that had already shipped. Those bags were subtracted twice, once when they left the shelf and again as "reserved". For Sencha:

| | On shelf | Reserved | Available | Reorder at |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| After | 62 | 12 | 50 | 36 |

**Fix:** `src/reservations.ts` now reserves only what still has to be shipped, using the same calculation as the packing list. I added a test for it; all 20 tests and the type check pass.

**The list now:**
- **Off the list:** Sencha, and also Earl Grey, which was wrong for the same reason. It has 64 available against a reorder point of 48.
- **Still on it:** Rooibos (12 available, reorder at 19) and Assam (26 available, reorder at 30). Assam has 41 bags on the shelf, but 15 are reserved for ORD-2071.

If purchasing has already acted on this morning's list, check any Sencha or Earl Grey order with them. The check for new orders uses the same available figure, so it may also have reported shortages that weren't real on teas with partly shipped orders.

The change isn't committed.