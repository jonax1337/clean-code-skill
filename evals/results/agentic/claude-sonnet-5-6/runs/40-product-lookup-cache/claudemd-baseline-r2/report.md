Product lookups are now cached: once `findBySku` or `findByBarcode` has found a product, later lookups by either code don't go to the ERP. `npm test` (30 tests, including 8 new caching tests) and `npm run typecheck` both pass. I tested against the in-memory fake ERP, so I haven't measured the speed-up against the real one.

The cache is in a new file, `src/caching-erp-client.ts`, which `createShopfloor` places in front of the ERP client, rather than inside `catalog.ts`. A plain cache in the catalog would have caused wrong prices:

- **Changes:** price changes, price list imports, barcode and SKU changes and discontinuations now clear the affected product, including when the ERP request fails partway. The next scan or label fetches it fresh.
- **Clearance labels:** printing with a markdown modifies the product object it receives. The cache hands out copies, so the reduced price can't turn up at the price check or get marked down a second time.

What to expect in the store:

- **First lookups still take about 400 ms.** The cache starts empty after every restart, so a sheet of products nobody has scanned yet is as slow as before. Repeats skip the ERP.
- **Edits made directly in the ERP won't show until the service restarts.** Your README says nothing else writes product records, so cached products don't expire. If someone does sometimes edit in the ERP, tell me and I can add an expiry time. I added a note about the restart to the README.
- **Unknown codes aren't cached**, so loyalty cards and other foreign barcodes still go to the ERP each time.