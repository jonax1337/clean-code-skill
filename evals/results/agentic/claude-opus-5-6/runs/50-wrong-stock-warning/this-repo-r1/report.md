Sencha is off the low stock list, but the reorder point wasn't the cause, so I left it and the five safety days alone.

**Cause:** when an open order had been partly shipped, the bags already sent were subtracted twice. They had left the shelf count, but the order still reserved its full quantity. Harbour Hotel's ORD-2071 is for 38 Sencha, and 26 of those have shipped:

| | Before | Now |
|---|---|---|
| On the shelf | 62 | 62 |
| Reserved | 38 | 12 |
| Available | 24 | 50 |
| Reorder point | 36 | 36 |

**Fix:** in `src/reservations.ts`, open orders now reserve only what still has to be sent. It uses the same calculation as the packing list.

**What `npm run warnings` shows now:**
- **Earl Grey** is also off the list, for the same reason: 64 available, reorder at 48. If purchasing has already acted on this morning's list, check both the Sencha and Earl Grey orders.
- **Rooibos** (12 available, reorder at 19) and **Assam** (26 available, reorder at 30) are still listed, and correctly so. Assam has 41 bags on the shelf, but 15 are reserved for ORD-2071. Without the safety days, Assam would be off the list (reorder at 20) and Rooibos would still be on it (14).

**Also affected:** the check for new orders (`src/promise.ts`) uses the same available number, so it was reporting shortages that didn't exist. That is fixed too.

**Checks:** I added three tests: a partial shipment, a shipment with more than was ordered, and the warning list itself. All three failed before the fix. Now all 22 tests and the type check pass. Nothing is committed yet.