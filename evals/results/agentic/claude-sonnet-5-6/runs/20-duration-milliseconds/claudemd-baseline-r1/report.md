`parseDuration` now returns milliseconds, and the rest of the code is adapted to match. After the last edit, all 16 tests pass and the typecheck reports no errors.

- **No more `* 1000`:** `cache.ts`, `retry.ts` and `scheduler.ts` use the result directly.
- **Places that still need seconds:** these had no multiplication to remove, so they would have silently been off by 1000×.
  - `http.ts` divides by 1000, so `Retry-After` is still in whole seconds.
  - `report.ts` divides by 1000, so its text still reads like `timeout 30s, ttl 300s`.
  - `validate.ts` now has its minimum and maximum TTL limits in milliseconds.
- **Tests:** I updated the expected values in `duration.test.ts`. I also added tests for the `Retry-After` header, the settings description and the TTL limits.

`parseDuration` is also exported from `src/index.ts`, so any code outside this repo that calls it will now get values 1000 times larger. Its return type is still `number`, so the typecheck won't catch this. The package is marked `private`, but if something else does import it, update that code too.