Products are now cached: once one has been fetched by SKU or barcode, later lookups by either code are answered from memory. All tests pass, including 8 new ones in `test/caching.test.ts`, and so does the typecheck. I tested against the in-memory ERP, not your real one. Nothing is committed yet.

The cache is a wrapper around the ERP client (`src/caching-erp-client.ts`), set up in `createShopfloor`. I put it there rather than inside `ProductCatalog` because maintenance and price list imports write straight to the ERP, and the cache has to see those changes.

**How it stays correct**
- **Changes show up straight away:** any price, barcode or SKU change, discontinuation or import row drops that product from the cache, so the next scan or label fetches it fresh. This also happens when a write fails, because the ERP may have applied it anyway.
- **Scans during a price change:** if a lookup is already under way when the product changes, its answer isn't cached, so an old price can't get stuck.
- **Markdown labels:** the label printer changes the prices on the product it receives. Callers therefore get a copy, and a clearance label can't affect later labels or price checks.

**What to know**
- **Still slow the first time:** each product still takes about 400 ms on its first lookup after a restart or a change. A label sheet fetches products one by one, so a sheet of 100 products not yet cached still takes about 40 seconds. Fetching several at once would fix that if the ERP can handle it.
- **Unknown codes aren't cached:** loyalty cards and other foreign barcodes go to the ERP every time. This keeps the cache from filling up with them, and newly added products are found immediately.
- **Direct ERP edits won't show:** cached products don't expire, because your README says all changes go through this service. If someone edits a cached product directly in the ERP, it only shows after a restart or the next change to that product through this service. I added a note on this to the README.