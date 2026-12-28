`findBySku` and `findByBarcode` now cache what they find, so a product fetched once, by either code, doesn't go to the ERP again until something changes. All 27 tests pass, including 5 new ones, and the typecheck is clean. I tested against the fake ERP only, so I haven't measured the speed-up on your scanners.

The cache is in `src/caching-erp-client.ts` and is wired in `src/shopfloor.ts`, so price changes, imports and renames go through it too.

- **Changes show straight away:** any write through the service empties the whole cache, even a failed one, since the ERP may have applied it anyway. A lookup that was still running during a change isn't kept.
- **Cost of that:** after a change, each product is fetched once more the next time it's needed. With a few dozen changes a day, that should matter little. A price list import empties it on each changed row.
- **Edits made directly in the ERP:** your README says nothing else writes product records, and the cache depends on that. If someone does edit one there, the old price can show until the next change through the service or a restart. If that can happen, I'd add an expiry time.
- **Unknown codes:** loyalty cards and other codes that find nothing still go to the ERP every time.
- **First scans:** the first lookup of each product after a restart still takes about 400 ms.

I also added a short note about the cache to the README. Nothing is committed.