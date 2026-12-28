# tea-stockroom

Stock keeping for a tea wholesaler. Every quantity is a number of 1 kg bags.

```
npm install
npm run warnings             # products that purchasing has to reorder
npm run packing -- ORD-2071  # what still has to be packed for an order
npm test                     # node --test
npm run typecheck            # tsc --noEmit
```

The commands read `data/`, which the nightly job exports from the shop.

## Terms

- **On hand**: the bags on the shelf, the sum of all movements in the ledger. Goods coming in are positive
  movements, goods going out are negative ones.
- **Reserved**: the bags on the shelf that are set aside for open orders.
- **Available**: on hand minus reserved, so what we can still sell. The low stock warning and the check for
  new orders (`src/promise.ts`) both work with this number.
- **Reorder point**: what we expect to sell during the supplier's lead time plus five safety days, rounded up
  to whole bags. A product that sells 14 bags a week and takes 10 days to arrive has a reorder point of
  14 / 7 * (10 + 5) = 30. Purchasing asked for the safety days after two late deliveries in spring.

A product is on the warning list when its available stock is at or below its reorder point.

## Orders

An order is `open` until everything on it has left the house, then it is `shipped`. It can go out in several
shipments. Each shipment is recorded on the order and posted to the ledger (`src/shipping.ts`). The same tea can
be on an order twice, for example when a part of it goes into gift boxes. A shipment may contain more than was
ordered, because we do not open sealed cartons.
