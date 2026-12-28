A product the service has already fetched is now answered from memory, whether it's looked up by SKU or barcode. `npm test` gives 33 passed, 0 failed (11 of the tests are new), and the type check is clean.

**How it works**
- The cache is a new `CachingErpClient` (`src/caching-erp-client.ts`) between the services and the ERP, wired in `createShopfloor`. `catalog.ts` is unchanged.
- I put it there because price, barcode and SKU changes, discontinuations and price list imports all pass through it too. Each one drops only the affected product, so the next scan or label fetches it fresh.

**Cases that could have shown a wrong price**
- **Clearance labels:** printing a markdown changes the product object it was given, so the cache hands out copies. Otherwise the reduced price would have reached the next scan.
- **Change during a lookup:** if a price changes while a lookup is still waiting for the ERP, that possibly old answer isn't kept.
- **Failed changes:** the product is dropped from the cache even if the ERP gives no answer, since the change may have gone through. Failed lookups aren't remembered either.

**What to expect**
- **First fetch is still slow:** each product takes about 400 ms once after every service restart or change. A sheet of 50 products not yet fetched still takes about 20 s, because labels are fetched one after another. Printing it again needs no ERP requests.
- **Unknown codes still go to the ERP:** loyalty cards and the like take 400 ms every time. You asked for products only, and remembering every foreign code would let the cache grow without limit.
- **No expiry:** this relies on the README's statement that nothing else writes product records. If someone edits a product directly in the ERP, the old data stays until the service restarts or changes that product. I added this to the README.

If the first print of a sheet is still too slow, the next step would be fetching several labels at once, provided the ERP can handle parallel requests.