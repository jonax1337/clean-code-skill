Lookups are now cached: once a product has been fetched by SKU or barcode, later scans and labels get it from memory without the 400 ms ERP call. All 27 tests (5 of them new) and the typecheck pass. I haven't measured it against the real ERP.

The cache is in a new file, `src/caching-erp-client.ts`, which sits between the service and the ERP rather than inside `catalog.ts`. That way `findBySku` and `findByBarcode` use it, and every write passes through it too.

Your README says the next scan and label must show a price change, so the cache handles these cases:
- **Changes:** price changes, imports, barcode and SKU changes and discontinuing all drop the cached product.
- **Failed writes:** the product is dropped even if the ERP reports an error, since it may have saved the change anyway.
- **Scans during a change:** a lookup that overlaps a write isn't cached, so an old price can't get stuck.
- **Markdowns:** label printing changes the product object it receives, so the cache only hands out copies. Otherwise a clearance price would have carried over to later scans.

What to expect:
- **First lookups are still slow.** Each product takes 400 ms the first time, and again after it changes or the service restarts. A label sheet of products nobody has scanned yet prints no faster the first time.
- **Unknown codes aren't cached.** Loyalty cards and other foreign barcodes still go to the ERP every time.
- **Direct ERP edits won't show.** This relies on your rule that all changes go through this service. If someone does edit a product directly in the ERP, restart the service; I added a note about this to the README.