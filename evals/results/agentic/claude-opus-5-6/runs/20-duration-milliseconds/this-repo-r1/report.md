`parseDuration` now returns milliseconds, and every caller in the repo is adapted, so nothing else changes in behaviour. All 17 tests pass and the type check is clean.

**Callers**
- **`cache.ts`, `retry.ts`, `scheduler.ts`:** the `* 1000` is gone.
- **`http.ts`, `report.ts`:** these relied on seconds without saying so, and now divide by 1000. `Retry-After` must be in seconds, and the settings report prints values like `30s`.
- **`validate.ts`:** the TTL limits are now in milliseconds (`MIN_TTL_MS`, `MAX_TTL_MS`). The limits themselves (5s to 1d) and the error messages are the same.

**Tests**
- I updated the expected values in `duration.test.ts` to milliseconds.
- The `Retry-After` header, the settings report and the exact TTL limits had no tests, so I added some. They passed on the original code. With only `parseDuration` changed, all of them failed except the just-above-maximum check, which can't detect this mistake.

**Code outside this repo:** `parseDuration` is exported from `src/index.ts`, and its name and type signature haven't changed. Any outside code that still multiplies by 1000 will silently get values 1000 times too large, with no compiler error. The package is marked private, so this may not affect you, but check any other project that imports it.