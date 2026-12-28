I fixed it, and Sencha is off the warning list. The reorder point wasn't the problem, so I left it and the five safety days as they were.

**Cause:** when part of an order shipped, those bags left the shelf count but were also still counted as reserved, so they were subtracted twice. Sencha has 62 bags on the shelf, and 12 are still owed to Harbour Hotel (ORD-2071). That leaves 50 available against a reorder point of 36, but the warning said 24.

**Fix:** `src/reservations.ts` now reserves only what still has to be shipped, using the same calculation as the packing list.

**Current list:**

| Tea | On the shelf | Reserved | Available | Reorder at | Warning |
|---|---|---|---|---|---|
| Sencha | 62 | 12 | 50 | 36 | no, removed |
| Earl Grey | 70 | 6 | 64 | 48 | no, removed |
| Rooibos | 17 | 5 | 12 | 19 | yes |
| Assam | 41 | 15 | 26 | 30 | yes |

- **Earl Grey** was a false alarm too, so check whether purchasing has already ordered either it or Sencha.
- **New orders:** the check in `src/promise.ts` uses the same available figure, so it was also reporting shortages too early on partly shipped teas. This fix corrects that as well.

I added two tests to `test/availability.test.ts`, for a partly shipped order and an over-shipped line. Both failed before the fix. All 21 tests and the type check now pass. Nothing is committed.