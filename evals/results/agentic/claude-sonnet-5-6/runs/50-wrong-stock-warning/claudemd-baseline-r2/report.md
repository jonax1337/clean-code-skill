Sencha is off the list now. The cause wasn't the reorder point or the safety days: bags that had already shipped on a part-shipped order were still counted as reserved, so they were subtracted twice.

| Sencha | Before | After |
|---|---|---|
| On the shelf | 62 | 62 |
| Reserved for ORD-2071 | 38 | 12 (26 of the 38 already shipped) |
| Available | 24 | 50 |
| Reorder point | 36 | 36 |

**Earl Grey was also a false alarm.** It drops off too, going from 40 to 64 available against a reorder point of 48. If purchasing has already been asked to reorder Sencha or Earl Grey, you may want to stop those orders.

**Still on the list:**
- **Rooibos:** 12 available, reorder at 19.
- **Assam:** 26 available, reorder at 30.

**The change:** the fix is in `src/reservations.ts`, which now reserves only what is still to be shipped. The check for new orders uses the same figure, so it was also turning down stock you could have sold on part-shipped orders.

I left the safety days alone, since purchasing asked for them. I added two tests to `test/availability.test.ts`, for a part shipment and an over-shipment. All 21 tests pass, the typecheck reports no errors, and I reran `npm run warnings` to get the list above. Nothing is committed.