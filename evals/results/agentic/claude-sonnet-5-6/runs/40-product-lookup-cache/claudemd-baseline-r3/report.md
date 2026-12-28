`findBySku` and `findByBarcode` now keep every product they find in memory, so it only goes to the ERP again after it has been changed. A product fetched by barcode is also cached for its SKU, and the other way round. `npm test` (30 pass) and `npm run typecheck` are clean after the last edit. I haven't run it against your real ERP, so I haven't measured the speed-up.

Your README says a change must show on the next scan and label, so the cache does this:

- **Changes made through the service:** price, barcode and SKU changes, new and discontinued products, and price list imports all drop the cached product. This happens even if the write reports an error, since the ERP may have applied it anyway.
- **A scan during a change:** if a write finishes while a lookup is still waiting for the ERP, that answer isn't cached.
- **Clearance labels:** the label printer edits the product it gets to apply the markdown, so the cache hands out copies. Otherwise the reduced price would have reached the till.
- **Unknown codes:** these aren't cached, so loyalty cards still cost 400 ms on every scan.

The new tests are in `test/catalog-cache.test.ts`. I also added two sentences to the README.

**What to expect on Saturday**
- **First lookups:** each product still takes 400 ms the first time after a restart, so the first label sheet can still be slow.
- **Edits outside the service:** cached products never expire. This relies on the README's statement that nothing else writes product records. If someone does edit one directly in the ERP, the old data shows until the service is restarted or the product is changed through it.