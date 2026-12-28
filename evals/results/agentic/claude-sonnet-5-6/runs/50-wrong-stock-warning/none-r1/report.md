I fixed it: Sencha is off the warning list. The reorder point wasn't the cause, so I left it and the five safety days as they were.

**Cause:** when an order shipped in part, the shipped bags left the shelf count but also stayed reserved until the whole order was complete, so they were subtracted twice. Harbour Hotel's order (ORD-2071) wants 38 Sencha and 26 have already gone:

| Sencha | On shelf | Reserved | Available | Reorder at |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| After | 62 | 12 | 50 | 36 |

The 62 matches your count.

**Change:** `src/reservations.ts` now reserves only what hasn't shipped yet. I added a test for this case; all 20 tests and the type check pass.

**What else changes:**
- **Earl Grey** was also a false warning and is now off the list. It has 64 available against a reorder point of 48.
- **Rooibos (12, reorder at 19) and Assam (26, reorder at 30)** are still listed, so those warnings stand.
- **New orders:** the check in `src/promise.ts` uses the same available figure, so it may also have been reporting shortages that didn't exist.

If purchasing hasn't placed this morning's Sencha or Earl Grey orders yet, tell them to hold off. The change isn't committed.