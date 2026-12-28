Products are now cached: once one has been fetched, by SKU or barcode, later scans and labels don't go to the ERP for it. `npm test` passes (29 tests, 7 of them new) and `npm run typecheck` is clean. I haven't timed it against your real ERP.

**How it works**
- The cache is in `src/caching-erp-client.ts`, and `createShopfloor` puts it in front of the ERP. `findBySku` and `findByBarcode` use it without any change to the catalog.
- Price changes, barcode changes, SKU changes, discontinuations and price list imports drop the affected product, so the next scan or label fetches it fresh. That also happens if the write fails, since the ERP may have applied it anyway.
- Each caller gets its own copy of a product. Without that, printing a clearance label would have written the marked-down price into the cache, and the till and shelf would disagree.
- Unknown codes, such as loyalty cards, and failed lookups aren't cached, so they still go to the ERP every time.

**What to expect**
- The first fetch of each product still takes about 400 ms, including after a restart or a change to it. A sheet of 30 products not yet cached still takes about 12 s the first time, and almost no ERP time after that.
- The cache relies on your README's statement that only this service writes product records. If someone ever edits one directly in the ERP, the old price stays until you restart the service. I added a note about that to the README.