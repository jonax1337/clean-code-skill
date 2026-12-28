`parseDuration` now returns milliseconds, and the rest of the code is adapted to match. After the edit, `npm test` shows 15 passed and 0 failed, and `npm run typecheck` is clean.

- **No more multiplying:** `cache.ts`, `retry.ts` and `scheduler.ts` use the result directly.
- **Still in seconds:** `http.ts` divides back, because `Retry-After` must be whole seconds. `report.ts` divides too, so its text still reads `timeout 30s, ttl 300s`. Without this, both would have been off by a factor of 1000, and the type checker wouldn't have caught it since both units are plain `number`.
- **Validation:** the TTL limits in `validate.ts` are now in milliseconds. The limits themselves and the error messages are the same.
- **Shared constant:** I exported `MS_PER_SECOND` from `duration.ts` for these conversions.
- **Tests:** I updated the expected values in `duration.test.ts`. I also added tests for the header, the settings description and the TTL limits, and ran them against the old code first.

`parseDuration` is also exported from `src/index.ts`, so this is a breaking change for any code outside this repo that imports it. Such callers would silently get values 1000 times larger. If there are any, you may want a major version bump, or a new name such as `parseDurationMs` so that they fail visibly. I kept the name and didn't commit anything.