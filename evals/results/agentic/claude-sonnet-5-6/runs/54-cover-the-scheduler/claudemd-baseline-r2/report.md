I added 28 tests in the new file `tests/scheduler.test.js`. `npm test` passes, 45 of 45, and `src/scheduler.js` is unchanged.

**What they pin down**
- Interval timing, including overrunning runs, and daily timing across both daylight-saving changes (fixed to `Europe/Berlin`, so results don't depend on the machine).
- Priority order and the pump limit.
- Retries, events, `upcoming()`, `cancel`, and `stop` followed by `start`.
- A full day with a copy of your four current beds, checking when each valve opens. This is the one most likely to show if the rework changes something for existing beds.

**Check that they catch changes:** I broke the scheduler on purpose in 10 ways and then restored it.
- Eight made tests fail.
- Changing the daily "exactly now" boundary made the run produce no result within 60 s, which is noticeable but not a clean failure.
- One (launching one job per wake-up) passed. As far as I can tell it behaves the same, because the scheduler wakes again at once for the next job.

**Odd behaviour to raise with Noor**

The tests expect what the code does now, so fixing any of these means updating the matching test on purpose.

1. **Retries stay used up.** Only a success resets the failure count. Once a bed has used its retries, later scheduled waterings get no retry until one succeeds.
2. **Daylight saving, two days late.** A daily time that the spring change skips (such as 02:30) runs at 03:30 that day, and also at 03:30 the *next* day. Your current 06:30 beds aren't affected.
3. **Restart keeps old failures.** `stop()` then `start()` drops a pending retry and restarts the intervals, but still remembers the earlier failures. This matters if pausing a bed is built the same way.