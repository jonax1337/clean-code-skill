Sencha is off the low stock list now, but the reorder point wasn't the cause, so I left it and the safety days alone. Sencha's reorder point is 36, and your 62 bags are well above that.

**The cause:** bags that had already gone out on a partly shipped order were counted twice. Harbour Hotel's order ORD-2071 is for 38 Sencha, and 26 of those have shipped. Those 26 had already left the stock count, but the tool still set aside all 38 instead of the 12 left to send. It therefore saw 24 available instead of 50.

**The fix:** only bags still to be sent now count as reserved (`src/reservations.ts`). I added two tests, one for partly shipped orders and one for shipments larger than the order. All tests and the typecheck pass.

| Tea | Available before | Available now | Reorder at | On the list? |
|---|---|---|---|---|
| Sencha | 24 | 50 | 36 | no longer |
| Earl Grey | 40 | 64 | 48 | no longer (same cause, ORD-2074) |
| Rooibos | 12 | 12 | 19 | yes |
| Assam | 26 | 26 | 30 | yes |

- **Purchasing:** if they've already acted on this morning's list, the Earl Grey reorder was a false alarm too. Rooibos and Assam really are low.
- **New orders:** the check for whether we can promise a new order uses the same available number. It was also too strict for these teas, and this fixes that too.

The changes aren't committed yet.