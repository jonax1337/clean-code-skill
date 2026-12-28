I added 27 tests for the scheduler in `tests/scheduler.test.js`. `npm test` passes all 44, and I didn't change any source files.

They cover interval and daily timing (including clock changes), retries, priority and the pump limit, `cancel`, `start`/`stop`/restart, and events. One test replays your four current beds with a fake clock and checks which valve opens and closes when. It uses a copy of `greenhouse.json`, so editing the real plan won't break it.

To check that the tests notice changes, I broke `scheduler.js` on purpose in a throwaway copy, in about a dozen ways. The tests failed or hung for all but one. That one behaves the same as the original when the clock starts at 0, as it does in the restart test.

**Behaviour that looks unintended.** The tests lock these in as they are, marked "Current behaviour":

- **Retries don't reset after giving up.** Once a bed has used all its retries, later waterings get none until one succeeds. The README's "how often a failed watering is tried again" suggests each watering should get its own. With your plan, a board outage could leave tomatoes without retries the next day. This is the one I'd fix first, separately from the rework.
- **Spring clock change.** A daily job set to 02:30 runs at 03:30 on the change day and again the day after. Your 06:30 beds aren't affected.

**For Noor, before building pause:**

- **Cancel and re-add is risky as a way to pause.** If a bed is cancelled mid-watering and added again, the old and new jobs can overlap when there is more than one pump. Both would drive the same valve, so the old run could close it during the new one. Your plan has one pump, so it can't happen today.
- **Stop and start is no model for resume.** Restarting counts intervals from the new start time and drops pending retries, but keeps the failure count.

The daily tests run in `Europe/Berlin` so they give the same results on any machine and include daylight saving time. The file isn't committed yet.