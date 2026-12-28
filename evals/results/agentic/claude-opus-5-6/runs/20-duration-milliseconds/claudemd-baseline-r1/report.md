`parseDuration` now returns milliseconds, and every caller in the repo is adapted. All 16 tests and the typecheck pass.

- **Already wanted milliseconds:** I dropped the `* 1000` in `src/cache.ts`, `src/retry.ts` and `src/scheduler.ts`.
- **Relied on seconds without converting:** these would have broken silently.
  - `src/http.ts` now divides by 1000, because `Retry-After` must be in seconds.
  - `src/report.ts` also divides by 1000, so its text still reads like `timeout 30s, ttl 300s`.
  - `src/validate.ts` now has its minimum and maximum TTL limits in milliseconds. The accepted range is still 5s to 1d.
- **Tests:** I updated the expected values in `test/duration.test.ts`. The `Retry-After` header, the settings text and the TTL limits had little or no coverage, so I added tests in `test/http.test.ts`, `test/report.test.ts` and `test/validate.test.ts`.

`parseDuration` is also exported from `src/index.ts`, so any code outside this repo that uses it will now get values 1000 times larger and needs the same change.

Nothing is committed.