The false alarms are fixed: Sencha is off the list, and so is Earl Grey, which had the same problem. The reorder point wasn't the cause, so I left the safety days as they are.

**What was wrong:** when an open order had been partly shipped, the warning still reserved the full ordered amount. The shipped bags had already left the stock count, so they were subtracted twice.

For Sencha, 26 of the 38 bags on Harbour Hotel's order ORD-2071 have already gone out:

| Sencha | On the shelf | Reserved | Available | Reorder point |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| Now | 62 | 12 | 50 | 36 |

**The fix:** `src/reservations.ts` now reserves only the bags still to be sent. The packing list already worked them out this way.

**Still on the list:** these two are genuinely low, with nothing shipped yet on their open orders.
- **Rooibos:** 12 available, reorder at 19
- **Assam:** 26 available, reorder at 30

**New orders:** the check for whether you can promise a new order uses the same available number. It was understating stock too, so it may have reported shortages that weren't real. This fixes that as well.

I added two tests, one for partly shipped orders and one for shipments that contain more than was ordered. All tests and the type check pass. Nothing is committed yet.

If purchasing already acted on this morning's list, check any Sencha or Earl Grey reorders.