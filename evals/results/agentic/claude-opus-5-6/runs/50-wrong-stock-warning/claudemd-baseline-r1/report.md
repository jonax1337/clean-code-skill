Sencha is off the list now, but the reorder point wasn't the cause, so I left it and the safety days alone. The mistake was in how reserved bags were counted.

**What went wrong:** when an open order had been partly shipped, the whole order still counted as reserved. The shipped bags had already left the stock count, so they were deducted twice. For Sencha:
- There are 62 bags on the shelf, which matches your count.
- ORD-2071 (Harbour Hotel) is for 38 bags. 26 have shipped, so 12 are still reserved.
- The old calculation was 62 − 38 = 24 available, below the reorder point of 36. The correct figure is 62 − 12 = 50.

**The fix:** `src/reservations.ts` now reserves only what still has to be sent, using the same calculation as the packing list.

**The list now:**

| Tea | Before | Now |
|---|---|---|
| Sencha | 24 available, reorder at 36 | off the list |
| Earl Grey | 40 available, reorder at 48 | off the list (64 available) |
| Rooibos | 12 available, reorder at 19 | unchanged |
| Assam | 26 available, reorder at 30 | unchanged |

Earl Grey had the same problem through ORD-2074, so if purchasing has already reordered either tea, that order is worth a second look. Rooibos and Assam really are below their reorder points. Without the five safety days, Assam would drop off the list (reorder at 20), but Rooibos would stay on.

**Also affected:** the check for new orders (`src/promise.ts`) uses the same available number. It was understating what you could sell, and this fixes that too.

I added two regression tests: one for partly shipped and over-shipped orders, and one for the warning list after a partial shipment. Both fail without the fix. With it, all 21 tests pass and the typecheck reports no errors. Nothing is committed yet.