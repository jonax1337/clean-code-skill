Once a product has been fetched, scans and labels now get it from memory instead of the ERP, whether they look it up by SKU or by barcode. `npm test` gives 34 passed (12 of them new), and the type check is clean. I haven't measured it against the real ERP.

**How it works**
- **Where the cache is:** it's a new `CachingErpClient` (`src/caching-erp-client.ts`) that `createShopfloor` puts around the ERP client. I put it there rather than in `ProductCatalog` because price changes and imports go through it too, so no write can miss the cache. `findBySku` and `findByBarcode` themselves are unchanged.
- **Changes show up right away:** saving, renaming or deleting a product drops it from the cache, so the next scan and label fetch the new record. This also happens when a write fails, because the ERP may have made the change before its answer got lost. A slow lookup that overlaps a price change can't put the old price back.
- **Markdown labels stay separate:** `printLabel` changes the prices on the product it receives. Each caller therefore gets its own copy, so a clearance label can't affect later labels or price checks.

**What to expect**
- **First lookups are still slow:** the first lookup of each product takes about 400 ms, including after a restart. A sheet of 100 different products nobody has scanned yet still takes about 40 s, because labels are fetched one at a time. Printing it again needs no ERP calls.
- **Unknown codes aren't cached:** loyalty cards and other foreign codes still go to the ERP every time. This keeps them from piling up in memory, and a newly added product is found immediately.
- **No expiry:** cached products stay until they are changed through this service. That relies on the README's statement that nothing else writes to product records. If someone edits one directly in the ERP, or you run a second instance of the service, the old data stays until a restart. I added a note on this to the README.