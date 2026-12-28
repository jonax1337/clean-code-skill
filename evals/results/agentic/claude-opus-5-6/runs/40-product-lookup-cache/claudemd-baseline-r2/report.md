Products are now cached: once one has been fetched, `findBySku` and `findByBarcode` answer from memory, whichever code found it first. All 31 tests pass (22 existing, 9 new) and the typecheck is clean. I tested against the in-memory ERP, not your real one, so I haven't measured the speedup.

**How it works**
- The cache is a wrapper around the ERP client, `src/caching-erp-client.ts`, and `createShopfloor` puts it in front of the catalog, maintenance and price list import. `catalog.ts` itself didn't need to change.
- **Changes show immediately:** any price, barcode or SKU change, import row or discontinuation drops that product from the cache, so the next scan or label gets the new record. A lookup that was already running when a change finishes can't put the old price back.
- **ERP failures:** failed lookups aren't cached. A failed save also drops the product, because the ERP may have applied the change before the connection was lost.
- **Clearance labels:** the label printer changes the product it receives, so the cache hands out copies. Without that, a markdown would have carried over to later labels and price checks.

**What to expect**
- **First lookups are still slow:** each product's first lookup after a service restart takes the full 400 ms. A sheet of products nobody has looked up yet prints as slowly as before, because labels are fetched one at a time.
- **Unknown codes still go to the ERP:** loyalty cards and other foreign codes aren't cached, since there could be any number of them.
- **Entries don't expire:** this relies on the README's rule that only this service changes products. If someone edits one directly in the ERP, the old record stays until this service changes that product or restarts. I added a note about the cache to the README.

Nothing is committed yet.