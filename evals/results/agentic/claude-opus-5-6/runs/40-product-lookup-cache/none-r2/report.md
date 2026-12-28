Once a product has been fetched, scans and labels for it no longer go to the ERP. It's cached under both codes, so a scan also covers later SKU lookups for that product. All tests and the typecheck pass, including 7 new tests. I haven't timed it against the real ERP, and nothing is committed.

The cache is a wrapper around the ERP client (`src/caching-erp-client.ts`), set up in `createShopfloor`. `catalog.ts` itself is unchanged. All reads and writes go through that wrapper, so:

- **Changes show straight away:** changing a price, barcode or SKU, discontinuing a product, or importing a price list drops the affected product from the cache. The next scan or label fetches it fresh.
- **ERP restarts:** failed lookups aren't cached. If a change gets no answer, the product is dropped anyway, because the ERP may have saved it.
- **Scan during a price change:** if a slow lookup overlaps with a change, its possibly outdated answer isn't cached.
- **Clearance labels:** printing a markdown label modifies the product it's given, so each caller gets its own copy. Otherwise the reduced price would have ended up in later scans and labels.

Some things to know:

- **First lookup is still slow:** each product takes the full 400 ms once after a service restart, so a sheet of products not seen yet is as slow as before. If that's a problem, `printSheet` could fetch several products at once.
- **Unknown codes still go to the ERP every time:** this includes loyalty cards. There's no limit to how many different ones get scanned, so I didn't cache them.
- **Changes made directly in the ERP won't show until the service restarts:** cached products don't expire, because your README says nothing else writes to them. I added a note about this there. If that ever changes, the cache will need a time limit.