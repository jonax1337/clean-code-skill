I added 30 tests for the scheduler in `tests/scheduler.test.js`; `npm test` now passes all 47. No source files changed, and nothing is committed.

**What's covered**
- Interval and daily timing, including daylight saving changes.
- Pump limit, priority order, retries, `cancel`, `stop` and restart, events and `upcoming()`.
- The four beds from `greenhouse.json` over their first 13 hours, with the exact time each valve opens. The plan is copied into the test, so editing the JSON file won't break it.

To check that the tests catch changes, I broke the scheduler in various ways on a temporary copy. One gap showed up, in the restart test, and I fixed it.

**Current behaviour you might not expect**
The tests lock these in as they are, without judging whether they're intended:

1. **Retries can stay used up.** The failure count resets only after a successful run. Once a bed has used all its retries, later slots get none until one succeeds. For the tomatoes, a second bad morning would mean one attempt and no retry.
2. **Spring clock change.** A daily time that gets skipped (such as 02:30) runs at 03:30 that day *and the next day*. No bed in the current plan is affected.
3. **Restart drops overdue runs.** After `stop()` and `start()`, every job is timed from scratch.

**For Noor**
- The third point matters for pausing: building "resume" from `stop`/`start`, or by cancelling and re-adding a bed, would shift an interval bed's schedule. Cancelling and re-adding would also reset its failure count.
- Pausing also raises questions these tests can't answer, such as whether a resumed bed catches up on a missed watering.
- If the rework changes any of the behaviour above on purpose, update the matching test along with it.

The test file sets the time zone to `Europe/Berlin`, so daily times give the same results on every machine.