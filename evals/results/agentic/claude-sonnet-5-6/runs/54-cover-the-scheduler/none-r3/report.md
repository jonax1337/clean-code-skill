I added `tests/scheduler.test.js` with 21 tests of what the scheduler does today. The full suite passes (38 of 38), and I changed no source code.

They cover interval and daily timing, the pump limit and priority order, retries, events, `upcoming()`, and `cancel`, `start` and `stop`. To check that they notice changes, I broke `scheduler.js` on purpose in several ways, then restored it. The tests caught every break but one: removing the timer reset in `cancel`, which leaves a leftover timer that these tests don't detect.

**One thing to check before the rework: a bed can lose its retries.** The failure count is only reset by a successful run. Once a bed has used up its retries, each later watering gets a single attempt with no retry, until one succeeds. The README says `retries` is "how often a failed watering is tried again", so I think this is a bug. It would matter most for a `daily` bed, after something like a board outage.

I pinned the current behavior, in the test marked "possibly unintended". If you want it fixed, it's better done separately, before the rework, with that test updated to match.

**For Noor:**
- **Stop and start:** `start()` after `stop()` restarts every interval from that moment and drops pending retries, but keeps the failure count. If pausing a bed reuses this logic, it will inherit that behavior.
- **Cancel and re-add:** pausing by `cancel` and then adding the bed again would reset its rhythm and failure count. From reading the code, doing that during a watering could also start a second run of the same bed if a pump is free. I haven't tested that case.
- **Clock changes:** the daily test spans 28 March 2027 to check that the watering time holds when clocks change. It only checks that on a machine whose time zone changes clocks that day, such as most of Europe. Elsewhere, including UTC build servers, it still passes but doesn't test the clock change.

The new file is not committed.