Products are now cached: once one has been fetched, later scans and labels don't go to the ERP again until it's changed or the service restarts. All 37 tests (15 of them new) and the type check pass. I also switched off the cache and its safeguards one at a time, and the matching new tests failed each time.

**How it works**
- **Where it sits:** the cache is a new `CachingErpClient` (`src/caching-erp-client.ts`), connected in `src/shopfloor.ts`, rather than code inside the catalog. `findBySku` and `findByBarcode` both use it. Maintenance and price list imports write through it too, so no change can bypass it.
- **Shared between codes:** a product fetched by barcode is also known by SKU, and the other way round.
- **Changes show immediately:** any change to a product removes it from the cache, so the next scan or label fetches it fresh. This also happens if the ERP's answer to a change gets lost. A slow lookup that overlaps with a change can't bring the old price back.
- **Clearance labels:** the label printer applies markdowns directly to the product it's given. The cache hands out copies, so a clearance price can't end up on later labels or scans.

**What to expect**
- **Speed:** a repeat lookup takes about 0.2 ms by barcode, even with all 6,000 products cached.
- **First fetch:** each product still takes 400 ms the first time after a restart. A sheet of 50 products that haven't been fetched yet takes about 20 seconds, and reprinting it is almost instant. Fetching those labels in parallel would help, but I left that alone.

**Good to know**
- **Unknown codes aren't cached:** loyalty cards and other foreign codes still take 400 ms per scan. There's no limit to how many there could be, and you only asked for products already fetched.
- **Nothing expires over time:** this relies on the README's statement that only this service changes products. If someone edits one directly in the ERP, the old data stays until that product is changed here or the service restarts. I added this to the README.
- **ERP restarts:** products already in the cache can still be scanned and printed while the ERP is down.