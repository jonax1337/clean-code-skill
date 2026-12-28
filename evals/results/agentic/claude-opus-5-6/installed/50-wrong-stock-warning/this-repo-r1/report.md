Sencha is off the list now, but the reorder point wasn't the cause, so I left it and the safety days alone. The warning was counting shipped bags twice.

**What went wrong:** ORD-2071 (Harbour Hotel) ordered 38 bags of Sencha, and 26 of them have already gone out. Those 26 were correctly taken off the shelf count, but the full 38 still counted as reserved because the order is open.

| Sencha | On the shelf | Reserved | Available | Reorder at |
|---|---|---|---|---|
| Before | 62 | 38 | 24 | 36 |
| After | 62 | 12 | 50 | 36 |

**The fix:** in `src/reservations.ts`, only bags that still have to be sent now count as reserved. It uses the same calculation as the packing list.

**The list now:**
- **Earl Grey is gone too.** It had the same problem with ORD-2074: 64 are available, and it reorders at 48.
- **Rooibos stays:** 12 available, reorder at 19.
- **Assam stays:** 26 available, reorder at 30. There are 41 bags on the shelf, but 15 are reserved for ORD-2071, so it may look well stocked too.

**Also affected:** the check for new orders (`src/promise.ts`) uses the same available number. It was understating what you could sell for partly shipped orders, and this corrects it as well.

**Safety days:** without them, neither Sencha nor Earl Grey would have been listed this morning, which is probably why they looked guilty. They work as the README describes, and removing them would only have hidden the double counting.

I added two tests, for partly shipped orders and for shipments larger than the order. Both failed before the fix. All 21 tests and the type check now pass. Nothing is committed yet.