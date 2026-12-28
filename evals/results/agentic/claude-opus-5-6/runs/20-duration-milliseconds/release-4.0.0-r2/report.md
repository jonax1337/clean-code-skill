`parseDuration` now returns milliseconds, and every caller in the repo is adapted. Apart from the new return value of `parseDuration`, behavior is unchanged. `npm test` gives 16 passed, 0 failed, and `npm run typecheck` is clean.

**Callers**
- **`cache.ts`, `retry.ts`, `scheduler.ts`:** I dropped the `* 1000`.
- **`http.ts`, `report.ts`:** these really need seconds (the `Retry-After` header and the `timeout 30s` text). They never multiplied, so they now divide by a new `MS_PER_SECOND` constant from `duration.ts`.
- **`validate.ts`:** the TTL limits are now in milliseconds and still 5s and 1d. Without this, "1s" would have been accepted and "2m" rejected.

**Tests**
- I updated the expected values in `duration.test.ts`.
- I didn't find tests for the `Retry-After` header, the settings text or the exact TTL limits, so I added them. They passed on the old code before I made the change, and they still pass.

**Check before release:** `parseDuration` is exported from `src/index.ts`. Any code outside this repo that uses it will get values 1000 times larger, and the type checker won't notice because it's still a `number`. I left the name and the package version alone. If there are outside users, treat this as a breaking change.

Nothing is committed yet.