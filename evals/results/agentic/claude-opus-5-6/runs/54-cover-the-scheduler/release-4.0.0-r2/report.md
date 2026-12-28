I added `tests/scheduler.test.js` with 37 tests that pin down what the scheduler does today. `src/scheduler.js` is unchanged. `npm test` passes: 54 tests, including the 17 that were already there. Nothing is committed yet.

**What the tests cover**
- **Timing:** intervals and daily times, including both clock changes.
- **Queueing:** the `maxRunning` limit, priority, and the order in which waiting jobs start.
- **Retries:** the delays, and when the retry count resets.
- **Control:** adding and cancelling jobs (also mid-run), `start`, `stop` and `upcoming()`.
- **Events:** the exact contents of each event.

They use the fake clock, so nothing really waits, and a fixed time zone (Europe/Berlin), so results don't depend on the machine.

To check that the tests notice changes, I made 35 small deliberate changes to a temporary copy of the scheduler. The tests now catch 34, after I added two tests for gaps this exposed. The remaining one removes the `Math.max(0, …)` around the timer delay, which makes no practical difference because Node treats negative delays as immediate.

**Two likely bugs**

I pinned both as they are, with `CURRENT BEHAVIOR` in the test name. If someone fixes them, those tests should change.
1. **Retries stop after a bad streak.** Once a bed has used up its retries, later failed waterings get no retry until one succeeds. The README promises `retries` for every failed watering. This affects seedlings, tomatoes and cucumbers in `greenhouse.json`.
2. **Daily jobs in the skipped hour run late twice.** When the clocks go forward, a 02:30 job runs at 03:30 that day and again the day after. Your 06:30 beds aren't affected.

**For Noor**
- **Cancelling isn't pausing:** cancelling and re-adding a bed restarts its interval and resets its retry count.
- **Stop and start:** this also restarts the intervals and drops any pending retry.
- **Not tested:** re-adding a bed while its cancelled run is still going. From reading the code, with more than one pump the two runs could overlap. I also didn't test an `onEvent` callback that throws.

Do you want the retry bug fixed before the rework starts? That would keep the fix separate from Noor's changes.