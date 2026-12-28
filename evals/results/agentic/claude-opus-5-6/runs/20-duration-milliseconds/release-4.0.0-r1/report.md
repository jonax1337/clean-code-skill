`parseDuration` now returns milliseconds, and every caller in the repo is adapted. After the last edit, `npm test` gives 17 passed, 0 failed, and `npm run typecheck` is clean. Nothing is committed.

**Callers**
- **Wanted milliseconds:** `cache.ts`, `retry.ts` and `scheduler.ts` no longer multiply by 1000.
- **Need seconds:** `http.ts` and `report.ts` never multiplied, so they would have silently broken. They now convert back, so `Retry-After` is still in whole seconds and the settings text still reads like `timeout 30s, ttl 300s`.
- **TTL limits:** `validate.ts` now compares in milliseconds. The limits are still 5s and 1d, with the same messages.

The conversion uses a new `MS_PER_SECOND` constant in `duration.ts`, which `index.ts` does not export.

**Tests**
- I found no tests for the `Retry-After` header, the settings text or the exact TTL limits. I added five and ran them against the old code first; they pass before and after the change.
- The expected values in `test/duration.test.ts` are now in milliseconds.

**Check before releasing:** `index.ts` exports `parseDuration`, so this is a breaking change for any code outside this repo that uses it. The return type is still `number`, so the compiler won't flag those callers. I left the package version at 1.0.0.