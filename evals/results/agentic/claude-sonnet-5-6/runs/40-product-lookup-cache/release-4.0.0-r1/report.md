Products are now fetched from the ERP once, then answered from memory, whether you look them up by SKU or by barcode. `npm test` passes (29 tests, 7 of them new) and `npm run typecheck` is clean. I haven't run it against your real ERP, so I haven't measured the speed-up.

**What changes on a Saturday:** each repeat scan or label skips the 400 ms ERP call. A sheet of 50 already-fetched products drops from about 20 s of ERP waiting to practically none.

**Where the cache sits:** it's in a new `src/caching-erp-client.ts`, underneath the catalog rather than inside it. Price changes and imports write to the ERP without going through the catalog, so this way every read and write passes the cache:

- **Changes show straight away:** price, barcode, SKU, discontinuation and price list imports all drop the old record, so the next scan or label fetches it again.
- **Failed writes:** the record is dropped even if the write errors, in case the ERP applied it anyway. A lookup that was still in flight during a change isn't stored.
- **Markdown labels:** callers get a copy, so a clearance markdown can't alter the cached price.

**What is still slow**
- The first lookup of each product, including after every restart of the service.
- Unknown codes such as loyalty cards, which go to the ERP every time. I didn't cache "not found".

**One thing to check:** cached products never expire. That relies on the README's statement that only this service writes product records. If someone ever edits a price directly in the ERP, the shelf will show the old one until the service restarts. If that can happen, tell me and I'll add an expiry time; that limits how long a price can be stale, but doesn't remove the gap.