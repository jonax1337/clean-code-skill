`findBySku` and `findByBarcode` now ask the ERP for a product only once, then answer from memory until that product changes or the service restarts. All 30 tests pass (8 of them new) and the typecheck is clean.

The cache is in a new file, `src/caching-erp-client.ts`, which sits between the service and the ERP, so `catalog.ts` itself is unchanged:

- **Changes show right away:** price changes, imports, barcode changes, SKU renames and discontinuations drop the cached product. This also happens when the write reports an error, since the ERP may have applied it anyway.
- **Markdowns stay on their label:** each caller gets its own copy, so a clearance price can't leak into later scans.
- **Unknown codes aren't cached:** loyalty cards still go to the ERP every time, and a newly added product is found at once.

What to expect on the shop floor:

- **First lookups are still slow:** each product costs about 400 ms the first time after a restart, so a label sheet of products nobody has scanned yet won't be any faster.
- **Changes made outside this service won't show:** your README says nothing else writes to the ERP's product records, and the cache depends on that. If someone does fix a price directly in the ERP, restart the service. I added a note about this to the README.

I tested against the in-memory fake ERP only, so I haven't measured the speed-up against the real one.