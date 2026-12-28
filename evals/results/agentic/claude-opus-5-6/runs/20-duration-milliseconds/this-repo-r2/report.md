`parseDuration` now returns milliseconds, and everything in the repo that calls it is adapted, so nothing else changes its behavior. All 16 tests and the type check pass.

- **Already wanted milliseconds:** `cache.ts`, `retry.ts` and `scheduler.ts` just lose their `* 1000`.
- **Really need seconds:** the `Retry-After` header (`http.ts`) and the settings text (`report.ts`) now divide by 1000, so their output is the same as before.
- **TTL limits:** `validate.ts` compares in milliseconds. The limits are still 5s and 1d, and the error messages are unchanged.

**Tests:** the header and the settings text had no tests, and the exact TTL limits weren't covered. I added four tests for these and ran them against the old code first, where they passed. In `duration.test.ts` I changed the expected values to milliseconds; the old ones failed after the change, as expected.

**Check before release:** `src/index.ts` exports `parseDuration`, so any code outside this repo that calls it will now get values 1000 times larger, with no type error to flag it. If there are such users, treat this as a breaking change. I left the version in `package.json` at 1.0.0.