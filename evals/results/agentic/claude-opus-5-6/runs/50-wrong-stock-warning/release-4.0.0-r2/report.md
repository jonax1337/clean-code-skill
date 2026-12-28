Sencha is off the low stock list, but the reorder point wasn't the cause, so I left it and the safety days alone. The real problem was that partly shipped orders were counted twice.

**What went wrong:** when part of an order ships, those bags leave the shelf count. The code still reserved the full ordered quantity, so shipped bags were subtracted a second time.

For Sencha, Harbour Hotel (ORD-2071) ordered 38 bags and 26 have shipped:

| | On the shelf | Reserved | Available | Reorder point |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| Now | 62 | 12 | 50 | 36 |

**Why it seemed like the safety days:** without them, Sencha's reorder point would be 21, so even the wrong figure of 24 would have stayed off the list. The extra days exposed the error, but they match what the README says purchasing asked for.

**The fix:** `src/reservations.ts` now reserves only what still has to be sent, using the same calculation as the packing list.

**The list now:**
- **Gone:** Sencha, and Earl Grey, which had the same problem (64 available, reorder at 48).
- **Still listed:** Rooibos (12 available, reorder at 19) and Assam (26 available, reorder at 30). Neither has a partly shipped order, so these warnings are real. If purchasing already ordered Sencha or Earl Grey because of the list, those orders are worth a second look.

**Also affected:** the check for new orders (`src/promise.ts`) uses the same available figure. It was understating what you could sell of these teas, and is now corrected too.

I added three tests: a partly shipped order, a shipment larger than ordered, and the warning list itself. They failed before the fix; now all 22 tests and the type check pass. Nothing is committed yet.