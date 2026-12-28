Sencha is off the warning list, but the reorder point wasn't the cause, so I left it and the five safety days alone.

**Cause:** when an open order had been partly shipped, the warning still set aside the full ordered quantity. The bags that had already gone out were subtracted twice: once from the shelf count and again as reserved. For Sencha:

| | Before | Now |
|---|---|---|
| On the shelf | 62 | 62 |
| Reserved for ORD-2071 (38 ordered, 26 already shipped) | 38 | 12 |
| Available | 24 | 50 |
| Reorder point | 36 | 36 |

**Fix:** `src/reservations.ts` now reserves only what still has to be sent, using the same calculation as the packing list (`unshippedLines`).

**The list now:**
- **Off the list:** Sencha, and also Earl Grey. It had the same problem with ORD-2074 and has 64 available, not 40, against a reorder point of 48.
- **Still on the list:** Rooibos (12 available, reorder at 19) and Assam (26 available, reorder at 30). Neither has had a partial shipment on its open orders, so these warnings are real.

If purchasing has already acted on this morning's list, they may want to revisit both the Sencha and Earl Grey orders.

**Also affected:** the check for new orders (`src/promise.ts`) uses the same available number. It was understating stock for these teas too, and may have reported shortages that weren't there. This fix corrects that as well.

**Tests:** I added three, covering partial shipments, shipments larger than the order, and the warning list itself. All three failed before the fix. Now `npm test` passes all 22, and the type check is clean. Nothing is committed yet.