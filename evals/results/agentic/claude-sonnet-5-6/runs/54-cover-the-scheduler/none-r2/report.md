I added `tests/scheduler.test.js` with 26 tests, and `npm test` now passes all 43. No source files changed, and the new file isn't committed.

**What's pinned down**
- **Timing:** interval and daily scheduling, skipped slots after long runs, and daily times across both clock changes.
- **Order and limits:** priority and tie-breaking, and how many beds can be watered at once.
- **Failures:** retry delays, running out of retries, and the events that get reported.
- **Controls:** `start`, `stop`, `cancel`, adding a job while running, and `upcoming`.
- **Your beds:** every valve opening over one day with the four beds now in `greenhouse.json`, copied into the test.

**Checking that they catch changes:** I broke a copy of the scheduler in 14 ways, and none got through. Most made tests fail. Two made the run hang instead, so if `npm test` never finishes during the rework, suspect a scheduling loop.

**Something that looks like a bug**
Once a bed has used up its retries, it gets **no more retries until a watering succeeds**. For example, if the tomatoes fail all three attempts today and fail again tomorrow, tomorrow's failure isn't retried. Stopping and starting the scheduler in the same process doesn't reset this either.

The tests record this as current behaviour. If it isn't what you want, fix it separately from the pause work and update the test "once retries are used up…" along with the restart test.

**Worth telling Noor**
If pausing a bed is built as `cancel` and then adding it again:
- An interval bed's times shift to count from the moment it's added back.
- Its failure count starts from zero.
- With more than one pump, adding it back while its old run is still going could start a second watering of the same bed.