Sencha is off the list now. The cause wasn't the reorder point, though: bags that had already shipped were being subtracted twice.

**What went wrong:** Harbour Hotel's order ORD-2071 is for 38 bags of Sencha, and 26 of them have already gone out. Those 26 were off the shelf count, but the full 38 were still being reserved for the order. So the warning saw 62 − 38 = 24 available, when only 12 bags are still owed and 50 are available. That is well above Sencha's reorder point of 36.

**The fix:** in `src/reservations.ts`, open orders now reserve only the bags that still have to be sent, using the same calculation as the packing list. I added two tests, for part-shipped and over-shipped orders. All tests and the typecheck pass.

| Tea | Available before | Available now | Reorder point | On the list? |
|---|---|---|---|---|
| Sencha | 24 | 50 | 36 | No longer |
| Earl Grey | 40 | 64 | 48 | No longer (same bug, ORD-2074) |
| Rooibos | 12 | 12 | 19 | Yes, really low |
| Assam | 26 | 26 | 30 | Yes, really low |

- **Safety days:** I left these alone. They work as the README describes, and purchasing asked for them after the late deliveries. They do make the list a bit longer: without them, Assam would be off it (reorder point 20), while Rooibos would still be on it.
- **New orders:** the check for whether we can promise a new order uses the same available number, so it was also understating stock. It's now corrected too.
- **Purchasing:** if they've already acted on this morning's list, let them know that Earl Grey was a false alarm as well as Sencha.

I haven't committed the changes.