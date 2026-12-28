# shopfloor

The shop-floor service of a garden centre. Hand scanners, the price check terminals and the label printer
talk to it, and it reads and writes the product records in the ERP. It runs as one process on the store server.

`createShopfloor(erp)` in `src/shopfloor.ts` wires everything together:

| Part          | File                 | What it does                                                          |
| ------------- | -------------------- | --------------------------------------------------------------------- |
| `catalog`     | `src/catalog.ts`     | Finds a product by SKU or by barcode                                  |
| `priceCheck`  | `src/price-check.ts` | Works out what a quantity of a scanned product costs                  |
| `labels`      | `src/labels.ts`      | Prints shelf labels, on request with a markdown for clearance         |
| `maintenance` | `src/maintenance.ts` | Adds and discontinues products, changes prices, barcodes and SKUs     |
| `priceLists`  | `src/price-lists.ts` | Imports the price list the buyers export from their spreadsheet       |

## Products

The ERP holds about 6,000 products. A product has one SKU (`GL-1040`) and one barcode, and both are unique.
People type SKUs in any case and with stray spaces, so everything that takes a SKU accepts `gl-1040` as well.
Scanners also pick up codes that are not ours, such as loyalty cards; those lookups find nothing and return `null`.

Buyers change a few dozen products on a normal day. All changes to product records go through this service;
nothing else writes to them. The price on the shelf has to match the till: once a change has gone through, the
next scan and the next label show it.

## The ERP

`HttpErpClient` in `src/erp-client.ts` talks to the ERP's REST interface. A product that does not exist is `null`,
everything else that goes wrong is an `ErpError`. The ERP restarts now and then during the day, and requests
fail for a few seconds while it does.

A lookup takes the ERP around 400 ms, so `CachingErpClient` (`src/caching-erp-client.ts`) remembers the products it
has fetched. Any change made through it empties the cache, which is why all changes have to go through it and not
through the `HttpErpClient` directly.

A price list import works row by row and stops at the first row the ERP refuses. The rows before it stay imported.

## Setup and tests

```
npm install
npm test            # node --test
npm run typecheck   # tsc --noEmit
```

The tests run against `FakeErp` (`test/fake-erp.ts`), an ERP in memory.
