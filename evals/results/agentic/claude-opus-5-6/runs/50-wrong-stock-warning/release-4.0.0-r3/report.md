Sencha is off the warning list now. The reorder point wasn't the cause, so I left it and the safety days alone.

**Cause:** bags from partly shipped orders were subtracted twice. When a shipment goes out, its bags leave the shelf count, but the full order quantity stayed reserved until the whole order was finished.

For Sencha, the ledger agrees with your count of 62 bags. Harbour Hotel's order ORD-2071 is for 38 bags, and 26 of those have already shipped:

| | Reserved | Available | Reorder at |
|---|---|---|---|
| Before | 38 | 24 | 36 |
| After | 12 | 50 | 36 |

**Fix:** `src/reservations.ts` now reserves only what still has to be sent, using the same calculation as the packing list.

**The list now:**
- **Earl Grey is also off.** It had the same problem with ORD-2074, and now shows 64 available against a reorder point of 48.
- **Rooibos and Assam are still on, correctly.** Rooibos has 12 available (reorder at 19) and Assam has 26 (reorder at 30). Nothing from their open orders has shipped yet, so those reservations are real.

The safety days do make the list longer: without them, Assam's reorder point would be 20 and it would drop off. The README says purchasing asked for them after late deliveries, so that's their decision.

**Also affected:** the stock check for new orders (`src/promise.ts`) uses the same available number. It was understating what you could sell, and this corrects it too.

**Tests:** I added three covering partial shipments, a tea shipped in excess, and the warning list itself. All three fail without the fix. With it, `npm test` gives 22 passed and 0 failed, and the type check is clean. Nothing is committed yet.