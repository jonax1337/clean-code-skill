Once a product has been fetched, later scans and labels for it no longer go to the ERP. `npm test` gives 35 passed, 0 failed (13 of them new), and the type check passes. I only ran it against the in-memory test ERP, not your real one.

**How it works**
- **Where it sits:** the cache is a new `CachingErpClient` (`src/caching-erp-client.ts`), wired up in `createShopfloor`. `findBySku` and `findByBarcode` use it without any change to the catalog.
- **Shared between SKU and barcode:** a product scanned by barcode is also ready for its label by SKU, and the other way round.

**Keeping the shelf price right**
- **Changes show immediately:** any price, barcode or SKU change, discontinuation or import row makes the cache drop that product, so the next scan fetches it fresh. This also happens when a write fails, because the ERP may have made the change before its answer got lost.
- **Slow lookups:** a lookup already under way when a change finishes isn't cached, so it can't bring the old price back.
- **Markdown labels:** these overwrite the prices on the product they're given. The cache hands out copies, so a clearance label can't lower the price for later scans.

**What to expect**
- **First fetch is still slow:** each product takes about 400 ms the first time, and again after a restart of this service or a change to that product. Label sheets fetch one product at a time, so a sheet of 300 products not seen yet still takes about 2 minutes; a repeat needs no ERP lookups. Fetching several at once would speed up that first run, if the ERP can take the load.
- **Unknown codes still go to the ERP:** loyalty cards and other foreign codes aren't cached, so they take 400 ms every time.
- **No expiry:** products stay cached until this service changes them or restarts. That relies on the README's statement that nothing else writes to product records. If someone edits one directly in the ERP, the old data stays until then.

I also added a short note on the cache to the README. Nothing is committed yet.