Once a product has been fetched, the service no longer goes back to the ERP for it, whether you look it up by SKU or by barcode. All 30 tests and the typecheck pass. I tested against the in-memory ERP, so I haven't measured the speed-up on the real one. Nothing is committed yet.

**Where it lives:** the cache is a wrapper around the ERP client, in `src/caching-erp-client.ts`, and `createShopfloor` sets it up. I put it there instead of inside `findBySku` and `findByBarcode` so that every write passes through it too. The catalog, labels, maintenance and price list code is unchanged.

**Keeping shelf and till prices the same:**
- **Changes show at once:** any price, barcode or SKU change, import or discontinuation drops the old record, so the next scan or label gets the new one.
- **Failed saves:** these drop the record too, because the ERP may have made the change even if its answer got lost.
- **Slow lookups:** if a price change finishes while a lookup is still running, that lookup's answer isn't cached, so the old price can't come back.
- **Clearance labels:** `printLabel` marks down the product it receives, so the cache hands out copies. Otherwise the clearance price would have ended up on later labels and scans.

**What still goes to the ERP:**
- **First lookups:** the first lookup of each product after a restart still takes about 400 ms. A label sheet fetches its products one at a time, so the first print of a sheet of new products is still slow. Fetching several at once would fix that if it bothers you.
- **Unknown codes:** loyalty cards and the like are looked up every time, because remembering them would let the cache grow without limit.

**Only safe with a single writer:** cached products never expire. That relies on the README's statement that this one process makes all product changes. If someone edits products directly in the ERP, or you run a second instance, old prices would stay until a restart. I added a note about this to the README.