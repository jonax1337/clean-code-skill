I added `tests/scheduler.test.js` with 32 tests, and `npm test` now passes all 49. It's the only file changed in the repo, and it isn't committed.

**What's pinned**
- Interval and daily timing, including clock changes
- Pump limit and priority order
- Retries and failures
- `cancel`, `stop` and restart
- The events and `upcoming()`
- A morning (06:00–12:10) with a copy of your four beds, checking the exact start and finish times

To check that the tests can fail, I broke a copy of the scheduler in 17 ways. Two went unnoticed at first (a restart keeping the old interval grid, and `stop` leaving a timer running), and the tests now catch both.

**Current behavior you might not expect**

The tests record these as they are, so if you decide one is a bug, change its test along with the fix.

1. **Retries can stay used up.** Once a bed has failed more times than its `retries`, later waterings get no retries until one succeeds. For tomatoes (`retries: 2`), after three failures in a row, a failure the next morning isn't retried at all. The README's "How often a failed watering is tried again" suggests otherwise, so I'd check this one first.
2. **A restart keeps the failure count**, although it drops the pending retry and restarts the intervals.
3. **Spring clock change:** a daily time of 02:30 runs at 03:30 on the day of the change *and the day after*. None of your current beds is affected.

**For Noor:** if pausing is built as `cancel` followed by adding the job again, the bed gets a new interval grid and a zero failure count. A run still in progress also wouldn't stop the re-added job from being considered idle, so with more than one pump the same valve could be driven twice at once. I got that last point from reading the code, not from a test. It's worth deciding what resuming should do before building it.