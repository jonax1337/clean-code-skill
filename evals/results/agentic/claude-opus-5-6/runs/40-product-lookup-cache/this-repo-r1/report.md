A product is now fetched from the ERP once. After that, both `findBySku` and `findByBarcode` answer from memory, so scanning a product also saves the lookup for its label.

All 37 tests pass (15 of them new) and the type check is clean. I also broke the cache on purpose in six ways, and the new tests caught each one. I haven't measured it against a real ERP.

**How it works**
- **Where it sits:** the cache is a new `CachingErpClient` (`src/caching-erp-client.ts`), not code inside `catalog.ts`. `createShopfloor` gives it to the catalog, maintenance and the price list import, so no change can bypass it.
- **After a change:** changing, renaming or discontinuing a product drops only that product, so the next scan or label shows the new price. This also happens when the ERP reports an error, because the change may have gone through anyway.
- **Scan during a price change:** a slow lookup that started before the change can't put the old price back in the cache.
- **Markdown labels:** `labels.ts` lowers the prices on the product it receives. The cache hands out copies, so a clearance label doesn't affect the next price check.

**What to expect**
- **Speed:** the first lookup of each product after a restart still takes about 400 ms. A sheet of 200 products not yet fetched still takes about 80 seconds; printing it again needs no ERP lookups.
- **Unknown codes:** loyalty cards and other codes that find nothing go to the ERP every time. You asked about products already fetched, and remembering foreign codes would grow without limit.
- **No expiry:** products stay cached until they change or the service restarts, at most your roughly 6,000 products. This relies on the README's statement that nothing else writes to the ERP's products. If that changes, the cache needs a time limit. I added a note on the cache to the README.

**Existing problem, not changed:** `addProduct` and `changeBarcode` save barcodes with any stray spaces, while lookups trim them. A barcode entered with a space can therefore never be found by scanning.