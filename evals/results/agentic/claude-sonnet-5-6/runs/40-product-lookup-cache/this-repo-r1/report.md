Lookups are now cached: once `findBySku` or `findByBarcode` has fetched a product, later lookups by either code don't go to the ERP. All 30 tests and the type check pass. I broke each safeguard on purpose, and a new test failed every time.

**What changed**
- The cache is in `src/caching-erp-client.ts`, and `src/shopfloor.ts` routes all reads and writes through it.
- A price change, price list import, barcode change, rename or discontinuation removes that product from the cache, so the next scan or label gets it fresh. This also happens if the write fails, since the ERP may have applied it anyway.
- A lookup still waiting while any write finishes isn't cached, so it can't store an old price.
- Callers get copies, so a markdown label can't change the cached price.
- I added tests in `test/caching.test.ts` and a short note in the README.

**What to expect**
- **Saturdays:** a product costs about 400 ms the first time, then no ERP call until it changes or the service restarts. A few hundred products means a few hundred slow lookups in total, not thousands.
- **Label sheets:** a sheet of products not yet cached is as slow as before, about 40 s for 100 different products.
- **Codes with no product:** loyalty cards and unknown SKUs still go to the ERP every time, so a newly added product is found straight away.
- **ERP restarts:** products already cached can still be scanned and printed while the ERP is down.

**One thing to watch:** there is no expiry, because the README says only this service changes product records. If someone ever edits a price directly in the ERP, the shelf will show the old one until you restart the service. If that can happen, tell me and I'll add an expiry time.