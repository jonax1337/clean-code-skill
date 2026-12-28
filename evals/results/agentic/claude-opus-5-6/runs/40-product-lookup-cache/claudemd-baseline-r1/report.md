`findBySku` and `findByBarcode` now go to the ERP only the first time a product is needed. After that it comes from memory until someone changes it. Fetching by SKU also covers later barcode scans of that product, and the other way round. All 31 tests pass, 9 of them new, and the typecheck is clean. I tested against the in-memory `FakeErp`, so I haven't measured the speed-up on your real one.

The cache is in a new file, `src/caching-erp-client.ts`, and `createShopfloor` puts it in front of the ERP client. `catalog.ts` itself didn't need to change. Because writes go through the cache too, it can keep prices right:

- **Changes show immediately:** changing a price, barcode or SKU, discontinuing a product or importing a price list drops the affected product from the cache. The next scan or label fetches it fresh.
- **Failed changes:** the product is dropped even if the ERP reports an error, since it may have saved the change before its answer got lost.
- **Slow lookups:** a lookup that was already running when a change went through can't put the old price back in the cache.
- **Markdown labels:** the label printer lowers prices directly on the product it receives. The cache hands out copies, so clearance prices don't leak into later labels or price checks.

Some behaviour to know about:

- **First lookups are still slow:** each product still takes the full 400 ms the first time after a service restart, so the first print of a big label sheet will be slow.
- **Unknown codes aren't cached:** loyalty cards and other codes that find nothing go to the ERP every time.
- **No expiry:** this relies on the README's statement that only this service changes products. If someone edits a product directly in the ERP, the old data stays until that product is changed here or the service restarts. I added a note on the cache to the README.

Nothing is committed yet.