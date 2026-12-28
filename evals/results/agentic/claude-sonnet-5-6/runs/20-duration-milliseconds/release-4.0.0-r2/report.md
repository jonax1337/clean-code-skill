`parseDuration` now returns milliseconds, and the rest of the code is adapted to match. After the change, `npm test` passed 16 of 16 and `npm run typecheck` reported no errors.

- **No more `* 1000`:** `cache.ts`, `retry.ts` and `scheduler.ts` use the result directly.
- **Converted back to seconds:** `http.ts` (`Retry-After`) and `report.ts` (the settings text) now divide by `MS_PER_SECOND`, so their output is unchanged. Without this they would have been 1000 times too large, and the type checker wouldn't have caught it, since both units are plain `number`. Durations are whole numbers of seconds or larger units, so the division never produces a fraction.
- **TTL limits:** `validate.ts` now compares in milliseconds, with the same 5s and 1d limits.
- **Tests:** I updated the expected values in `duration.test.ts`. I also added tests for `Retry-After`, the settings text and the TTL limits, and ran them against the old code first (16 of 16 passed there too).

`parseDuration` is also exported from `src/index.ts`, so any code outside this repo that imports it will now get values 1000 times larger and needs the same adjustment.

Nothing is committed.