Sencha is off the warning list. The reorder point wasn't the cause: the program was subtracting already-shipped bags twice.

**Sencha:** you counted 62 bags, and the ledger agrees. ORD-2071 ordered 38 and 26 have shipped, so only 12 are still owed, which leaves 50 available against a reorder point of 36. The program was reserving all 38 and showing 24.

**Fix:** `src/reservations.ts` now reserves only what hasn't shipped yet, using the same calculation as the packing list. I added two tests in `test/availability.test.ts`, which failed before the fix. All 21 tests and the type check now pass.

**The list now:**
```
TEA-021 Rooibos: 12 available, reorder at 19
TEA-003 Assam: 26 available, reorder at 30
```

- **Earl Grey** also came off, for the same reason: it has 64 available against a reorder point of 48. If purchasing has already acted on this morning's list, check for an Earl Grey order as well as the Sencha one.
- **New orders:** the check in `src/promise.ts` uses the same available figure, so it was also reporting too little stock for part-shipped teas. It may have flagged shortages that didn't exist.
- **Safety days:** I left the five days as they are. They do raise every reorder point (Sencha's from 21 to 36), so if the list still feels long, that's a question to take up with purchasing, who asked for them.

I haven't committed the change.