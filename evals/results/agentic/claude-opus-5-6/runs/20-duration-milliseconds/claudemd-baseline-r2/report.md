`parseDuration` now returns milliseconds, and every caller in the repo is adapted. All 16 tests and the typecheck pass. Nothing is committed.

**Callers that wanted milliseconds:** I dropped the `* 1000` in `src/cache.ts`, `src/retry.ts` and `src/scheduler.ts`.

**Callers that relied on seconds:** these had no multiplication, so they would have broken silently.
- **`src/http.ts`:** divides by 1000, so `Retry-After` is still in whole seconds.
- **`src/report.ts`:** divides by 1000, so the text still reads like `timeout 30s, ttl 300s`.
- **`src/validate.ts`:** the minimum and maximum TTL limits are now in milliseconds. The accepted range is still 5s to 1d.

**Tests:** I updated the expected values in `test/duration.test.ts`. I also added tests for the `Retry-After` header, the settings text and the TTL limits, since the header, the text and the lower limit had no coverage.

`src/index.ts` exports `parseDuration`, so any code outside this repo that uses it will now get values 1000 times larger. The type is still `number`, so the compiler won't flag it. If you have such users, treat this as a breaking change; I left the package version at 1.0.0.