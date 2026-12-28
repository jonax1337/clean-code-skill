`findBySku` and `findByBarcode` now ask the ERP for a product only the first time. After that it comes from memory, whether it's looked up by SKU or by barcode. All 30 tests and the type check pass. I broke the cache on purpose in six ways, and a new test failed each time.

**What it means on a Saturday**
- A repeat scan or label no longer waits the 400 ms.
- The first lookup of each product still does. For 300 products that's about 2 minutes of ERP waiting in total, spread over the first scans, and again after each restart of the service.

**Price changes**

The cache is in `src/caching-erp-client.ts`, between the service and the ERP, so lookups and changes both pass through it.
- A price change, price list import, barcode or SKU change, or discontinuation drops that product from the cache, so the next scan or label fetches it fresh.
- It's also dropped if the change fails, because the ERP may have saved it before the answer got lost.
- A lookup that overlaps a change isn't cached, so a late answer can't bring back the old price.

**One thing to check:** cached products don't expire. This relies on the README's statement that nothing else writes to product records. If someone does edit a product directly in the ERP, or restores a backup there, the service shows the old data until you restart it. A price change made through the service would also save the old values of that product's other fields over the direct edit. If that can happen, I can add an expiry time, which limits how long data stays stale.

**Other details**
- Unknown codes, such as loyalty cards, aren't cached, so they still go to the ERP every time.
- I added a short paragraph about the cache to the README, and the tests are in `test/caching.test.ts`.
- I noticed, but didn't change, that `addProduct` and `changeBarcode` save barcodes without trimming spaces, while scans are trimmed. A barcode entered with a stray space would never be found by scanning.