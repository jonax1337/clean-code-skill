Once a product has been fetched, scans, quotes and labels get it from memory instead of the ERP. One fetch covers both its SKU and its barcode. All 32 tests pass (10 are new), and the typecheck is clean. I tested against the in-memory ERP only, so I haven't measured the speedup on your real one.

The cache is in a new `src/caching-erp-client.ts`, which `createShopfloor` wraps around the ERP client. `findBySku` and `findByBarcode` themselves are unchanged. It sits there because every product change passes through it too, so shelf and till prices stay matched:

- **Changes show straight away:** any price, barcode or SKU change, price list import or discontinuation drops the product from the cache, and the next lookup fetches it fresh. This also happens when a change fails, because the ERP may have applied it even if its answer got lost.
- **Slow lookups can't bring back old prices:** if a price changes while a scan is still waiting for the ERP, that scan's answer isn't cached.
- **Clearance labels stay separate:** printing a markdown label modifies the product it gets, so the cache hands out copies. Otherwise the reduced price would have ended up in later labels and quotes.

**What to expect in use:**
- **Still about 400 ms:** the first lookup of each product after a service restart or a change to it. Label sheets still fetch uncached products one at a time, so the first print of a sheet stays slow.
- **Unknown codes aren't cached:** loyalty cards and the like still go to the ERP on every scan.
- **All changes must go through this service:** cached products don't expire. If someone edits a product directly in the ERP, the old data can stay until the product is changed here or the service restarts. I added this to the README.

Nothing is committed yet.