`parseDuration` now returns milliseconds, and the rest of the code is adapted to match. All 16 tests and the type check pass.

- **`* 1000` removed:** `cache.ts`, `scheduler.ts` and `retry.ts` now use the result directly.
- **`/ 1000` added:** two places need seconds. `Retry-After` in `http.ts` must be whole seconds, and `describeSettings` in `report.ts` prints seconds. Neither output changes, and the division is always exact because the smallest unit you can write is `s`.
- **TTL limits:** the constants in `validate.ts` are now in milliseconds. The limits and error messages are the same.
- **Tests:** I added tests for the `Retry-After` header, the settings description (both in new files) and both sides of the TTL limits. They passed before the change and still pass. I updated the expected values in `duration.test.ts` to milliseconds.

`parseDuration` is also exported from `src/index.ts`, so any code outside this repo that calls it will now get values 1000 times larger. TypeScript won't flag this because the return type is still `number`. If there are such callers, update them along with this change.

I haven't committed anything.