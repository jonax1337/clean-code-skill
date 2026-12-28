The false alarm is fixed, and Sencha is off the list. The cause was the available stock figure, not the reorder point, so I left the safety days alone.

**What went wrong:** when an open order had been partly shipped, the shipped bags were subtracted twice. They came off the shelf count, but the full order also stayed reserved. For Sencha:
- **On the shelf:** 62 bags, matching your count.
- **Harbour Hotel's order (ORD-2071):** 38 bags, of which 26 have already gone out, so only 12 are still reserved.
- **Available:** 62 − 12 = 50, above the reorder point of 36. The old code reserved all 38 and got 24.

**The fix:** reservations now count only the bags still to be sent (`src/reservations.ts`), using the same calculation as the packing list. The check for new orders uses the same available figure, so it was also understating stock and should now be right too.

**The list now:**

| Tea | Available | Reorder point | Status |
|---|---|---|---|
| Sencha | 50 | 36 | off the list |
| Earl Grey | 64 | 48 | off the list (same bug) |
| Rooibos | 12 | 19 | still listed |
| Assam | 26 | 30 | still listed |

Rooibos and Assam are genuinely below their reorder points. If purchasing already acted on this morning's list, the Sencha and Earl Grey orders are worth a second look.

**Checks:** I added three regression tests: partly shipped orders, shipments larger than the order, and the warning list itself. All three fail without the fix. With it, all 22 tests and the typecheck pass. Nothing is committed yet.