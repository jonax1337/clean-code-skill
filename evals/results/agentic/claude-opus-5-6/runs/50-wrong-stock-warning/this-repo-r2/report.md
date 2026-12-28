Sencha is off the warning list now, but the cause wasn't the reorder point. **Partly shipped orders were counted twice**, so I left the safety days alone.

When part of an order ships, those bags leave the shelf count. The order still reserved its full quantity until everything had gone, so the shipped bags were subtracted a second time.

| | On the shelf | Still to ship | Available before | Available now | Reorder at |
|---|---|---|---|---|---|
| Sencha (ORD-2071, 26 of 38 shipped) | 62 | 12 | 24 | **50** | 36 |
| Earl Grey (ORD-2074, 24 of 30 shipped) | 70 | 6 | 40 | **64** | 48 |

**The fix:** open orders now reserve only what still has to be shipped (`src/reservations.ts`). It uses the same calculation as the packing list, so teas listed twice on an order and over-shipped cartons are handled too.

**What's left on the list:** Rooibos (12 available, reorder at 19) and Assam (26 available, reorder at 30). Both are really below their reorder points, and neither has a partly shipped order.

**New orders are affected too:** the check for whether we can promise an order (`src/promise.ts`) uses the same available number. It was reporting shortages for teas we could have sold, and that is fixed as well.

**Tests:** all 23 tests and the type check pass. Four of those are new, covering partial shipments, a tea listed twice, over-shipment and the warning list itself; all four fail without the fix.

**Safety days:** they do raise every reorder point (Sencha's would be 21 instead of 36), so the list is somewhat longer by design. The README says purchasing asked for them after two late deliveries, so changing them would be a decision for purchasing. Even without them, the old count would have dipped too low after larger partial shipments.