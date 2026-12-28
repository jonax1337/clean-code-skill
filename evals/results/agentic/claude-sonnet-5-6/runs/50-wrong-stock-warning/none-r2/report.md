I fixed the warning: Sencha and Earl Grey are now off the list. Tests pass (20, including a new one for partly shipped orders), and so does the typecheck.

**Cause:** it wasn't the reorder point. An open order kept its full quantity reserved even after part of it had shipped, so those bags were subtracted twice: once when they left the shelf and again as reserved. The fix in `src/reservations.ts` reserves only what still has to be shipped. I left the safety days and reorder points as they were.

| Tea | On shelf | Still reserved | Available (before → now) | Reorder at | On the list? |
|---|---|---|---|---|---|
| Sencha | 62 | 12 | 24 → 50 | 36 | No |
| Earl Grey | 70 | 6 | 40 → 64 | 48 | No |
| Rooibos | 17 | 5 | 12 (unchanged) | 19 | Yes |
| Assam | 41 | 15 | 26 (unchanged) | 30 | Yes |

- **Purchasing:** if they've already acted on this morning's list, tell them Sencha doesn't need reordering, and check Earl Grey too.
- **New orders:** the check in `src/promise.ts` uses the same available figure, so it was also reporting shortages too early after partial shipments. This fix corrects that as well.

The changes aren't committed.