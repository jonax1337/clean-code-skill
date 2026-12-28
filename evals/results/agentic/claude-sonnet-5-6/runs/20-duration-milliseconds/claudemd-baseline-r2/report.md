`parseDuration` now returns milliseconds, and the code that uses it is updated to match. All 16 tests and the typecheck pass.

- **Dropped the `* 1000`:** `cache.ts`, `retry.ts` and `scheduler.ts`.
- **Added `/ 1000`:** `http.ts` and `report.ts` still need seconds, so `Retry-After` and the settings text read the same as before. Without this they would have been off by a factor of 1000, with no type error to warn you.
- **Validation:** the TTL limits in `validate.ts` are now in milliseconds, with the same 5s and 1d bounds.
- **Tests:** I updated the expected values in `duration.test.ts`. I also added tests for `Retry-After`, the settings text and the TTL bounds.

`parseDuration` is also exported from `src/index.ts`, so any code outside this repo that imports it will now get values 1000 times larger. If there is such code, it needs the same change.