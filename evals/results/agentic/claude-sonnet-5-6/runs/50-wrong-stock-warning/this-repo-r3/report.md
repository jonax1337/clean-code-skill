I fixed it: Sencha and Earl Grey are now off the warning list. The reorder point wasn't the cause, so I left it and the safety days as they are.

**Cause:** shipped bags were subtracted twice. A shipment takes them out of the stock ledger, but a partly shipped order stays open, and its full quantity was still counted as reserved.

| Sencha | Before | After |
|---|---|---|
| On the shelf | 62 | 62 |
| Reserved for ORD-2071 | 38 | 12 (26 already shipped) |
| Available | 24 | 50 |
| Reorder point | 36 | 36 |

**Fix:** `src/reservations.ts` now reserves only what still has to be shipped, using the same calculation as the packing list. I added two tests to `test/availability.test.ts`, for a partial shipment and an over-shipment. Both failed before the fix; now all 21 tests and the type check pass.

**The list now:**
- **Rooibos:** 12 available, reorder at 19
- **Assam:** 26 available, reorder at 30

Both are still at or below their reorder points with the corrected numbers. Without the five safety days, Assam's point would be 20 and Rooibos's 14, so both would drop off. That would hide the double count's effect on other teas rather than fix it, and purchasing asked for that cover after late deliveries.

**Also affected:**
- **New orders:** the check in `src/promise.ts` uses the same available number, so it was understating what you could sell. It may have reported shortages that weren't real.
- **Purchasing:** if they've already acted on this morning's warning, tell them Sencha didn't need reordering. Check Earl Grey too: it was wrongly listed at 40 available and actually has 64, against a reorder point of 48.

The change isn't committed.