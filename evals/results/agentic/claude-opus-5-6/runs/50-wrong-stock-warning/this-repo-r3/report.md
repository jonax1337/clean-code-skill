Sencha is off the warning list now, but the cause was the reservations, not the reorder point or the safety days.

**Cause:** when an order went out in several shipments, the bags already sent were still counted as reserved. They had also left the shelf count, so they were subtracted twice. Harbour Hotel's order (ORD-2071) is for 38 bags of Sencha, and 26 of those have shipped:

| | On hand | Reserved | Available | Reorder point |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| Now | 62 | 12 | 50 | 36 |

**Fix:** in `src/reservations.ts`, open orders now reserve only what still has to be sent, using the same calculation as the packing list.

**The list now:**
- **Gone:** Sencha, and Earl Grey, which had the same problem with ORD-2074. It has 64 available and a reorder point of 48.
- **Still listed:** Rooibos (12 available, reorder at 19) and Assam (26 available, reorder at 30). Neither has a partial shipment, so these warnings are real. Assam has 41 bags on the shelf, but 15 are reserved for Harbour Hotel.

**Also affected:** the check for new orders (`src/promise.ts`) uses the same available number. It was reporting shortages for tea you could have sold, and that is fixed too.

**Tests:** I added three, covering an order sent in parts, a shipment with more than was ordered, and the warning list after a partial shipment. All three failed before the fix. All 22 tests and the type check pass now.

I left the reorder point alone: it matches the README, and purchasing asked for the safety days. They do make the list longer by design. Without them, Rooibos (reorder point 14) would still be listed, but Assam (20) would not.

If purchasing has already acted on this morning's list, check the Sencha and Earl Grey orders. Nothing is committed yet.