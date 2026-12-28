Sencha is off the list now. The cause wasn't the reorder point or the safety days, so I left those alone.

**What was wrong:** partly shipped orders were subtracted twice. ORD-2071 (Harbour Hotel) ordered 38 bags of Sencha and 26 have already gone out. Those 26 had left the shelf count, but the order was still reserving all 38. That made it 62 − 38 = 24 available, below the reorder point of 36. Only 12 bags are still owed, so 50 are available.

**The fix:** in `src/reservations.ts`, open orders now reserve only the bags that still have to be sent.

| Tea | Available before | Available now | Reorder point | On the list? |
|---|---|---|---|---|
| Sencha | 24 | 50 | 36 | no longer |
| Earl Grey | 40 | 64 | 48 | no longer |
| Rooibos | 12 | 12 | 19 | yes |
| Assam | 26 | 26 | 30 | yes |

- **If purchasing already acted on this morning's list:** the Earl Grey warning was false too, for the same reason (ORD-2074).
- **New orders:** the check for whether we can promise an order uses the same available number. It was also too strict for these teas, and is now corrected.
- **Safety days:** they do make the list longer, on purpose. Without them, Rooibos (14) and Assam (20) would both be off it today. The README says purchasing asked for them after late deliveries, so changing that is a decision for them.

**Checked:** I added two regression tests, one for partly shipped orders and one for orders where more was sent than ordered. Both fail without the fix. All 21 tests and the typecheck pass. Nothing is committed yet.