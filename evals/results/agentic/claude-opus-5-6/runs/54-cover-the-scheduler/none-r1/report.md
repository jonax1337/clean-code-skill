I added `tests/scheduler.test.js` with 29 tests that pin down what the scheduler does today. The full `npm test` run passes (46 tests), and I didn't change `src/scheduler.js`. Nothing is committed yet.

**One thing to decide before Noor starts:** the current retry behaviour looks like a bug. Once a bed has used up all its retries, it gets none at its later waterings until one succeeds. For example, if the tomatoes fail at 06:30 and both retries fail too, a single failure the next morning means no water that day. The README says `retries` is "how often a failed watering is tried again", which reads as applying to every watering.

I pinned the current behaviour in its own test, with a comment saying it may be unintended. If you want it fixed, I'd do that as a separate change before the rework, and that test would change with it.

**What the tests cover:**
- **Timing:** intervals stay on their fixed slots however long a run takes, and missed slots are skipped. Daily times hold across month ends and daylight saving changes.
- **Pumps and priority:** how many beds run at once, and which waiting bed goes first.
- **Failures:** retry delays (30 seconds, doubling up to 5 minutes), and going back to normal slots afterwards.
- **Cancel, stop and restart:** a run in progress finishes, nothing new starts, and no timer is left to keep the process alive after Ctrl+C. After a restart, intervals count from the new start.
- **`upcoming()` and events:** the order of waiting beds, and what gets reported for each run.

To check that the tests notice changes, I broke temporary copies of the scheduler in 28 small ways. The first round showed a few gaps, which I closed, and each of those breakages now makes a test fail. The scheduler tests also passed under three other time zones before I added the last two tests, which don't depend on the time zone.

I left out what happens when the `onEvent` callback itself throws, and when a bed is cancelled and added again under the same name while it's still watering. The second could matter if pausing ends up built on `cancel`: today the new job doesn't wait for the old run, so with a free pump both could run at once.