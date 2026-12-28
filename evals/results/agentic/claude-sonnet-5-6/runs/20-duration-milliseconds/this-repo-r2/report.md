`parseDuration` now returns milliseconds, and the rest of the code is adapted to match. All 16 tests and the type check pass.

- **No more `* 1000`:** I removed it in `cache.ts`, `retry.ts` and `scheduler.ts`.
- **Places that need seconds:** `rateLimitHeaders` (`Retry-After`) and `describeSettings` now divide by 1000, so their output is unchanged. The result is always a whole number, because the smallest unit is `s`.
- **TTL limits:** `validate.ts` now compares in milliseconds. The limits (5s to 1d) and error messages are the same.
- **Tests:** I updated the expected values in `duration.test.ts`. I also added tests for the header, the settings text and both TTL limits, and ran them against the old code first, where all passed.

`parseDuration` is exported from `src/index.ts`, so this is a breaking change for any code outside this repo that uses it. TypeScript won't flag it because the return type is still `number`, so such callers would silently be off by a factor of 1000. If there are any, tell them, and consider a major version bump.