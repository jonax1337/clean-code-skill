Fixed: Sencha is off the warning list. The cause wasn't the reorder point. Open orders kept reserving bags that had already shipped, so those bags were subtracted twice: once when they left the shelf and again as "reserved".

For Sencha, you counted 62 bags, which matches the ledger. Order ORD-2071 is for 38 and 26 have gone, so only 12 should be reserved. That leaves **50 available against a reorder point of 36**. Before the fix it showed 24.

The fix is in `src/reservations.ts`: only unshipped bags are reserved now. I added a test for partial and over-shipments, which fails without the fix and passes with it. All 20 tests and the type check pass.

`npm run warnings` on the current data now gives:

| Tea | Available | Reorder at | Status |
|---|---|---|---|
| Sencha | 50 | 36 | off the list |
| Earl Grey | 64 | 48 | off the list |
| Rooibos | 12 | 19 | still listed |
| Assam | 26 | 30 | still listed |

- **Purchasing:** if they haven't ordered yet, tell them to hold off on Sencha, and on Earl Grey if that was passed on too.
- **New orders:** the check in `src/promise.ts` uses the same available figure, so it was also reporting shortages too readily on partly shipped teas. That's fixed by the same change.
- **Safety days:** I left them as they are, since purchasing asked for them. Assam is listed only because of them (without them its reorder point would be 20). Rooibos would be listed either way.