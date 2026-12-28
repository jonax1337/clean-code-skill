I added `tests/scheduler.test.js` with 27 tests that pin down what the scheduler does today, and `src/scheduler.js` is unchanged. `npm test` passes with all 44 tests.

They cover:
- **Timing:** interval rhythm, skipped slots, and daily times, including both daylight saving changes. The file fixes its timezone to Berlin so the results don't depend on the machine.
- **Pumps and order:** the limit on simultaneous runs, priority, and the order of beds due at the same time. For example, tomatoes go before cucumbers at 06:30 because they come first in the plan.
- **Failures:** retry delays and when the rhythm resumes.
- **Control:** `cancel`, `start`, `stop`, restarting and `upcoming`.

To check that the tests notice changes, I made 20 small deliberate changes to a scratch copy of the scheduler. The tests caught 18. The other two don't point to a gap: one makes no visible difference to when jobs run, and the other only had no effect because the test clock starts at 0.

**Likely bug, for you and Noor to decide:** once a bed has used up its retries, it gets none at later slots until a watering succeeds. If the tomatoes fail all their attempts one morning, they get only one attempt the next morning, not the three that `retries: 2` suggests. The README doesn't mention this.

I pinned it as it is, in "once the retries are used up, later slots get none until a run succeeds", with a comment that it may not be intended. If you fix it, that test should change too.

Two other oddities are not pinned:
- If a bed is cancelled, or the scheduler is stopped, while a watering is running and that watering then fails, the log can still announce a retry that never happens. This could matter for pausing if it builds on `cancel`.
- If `onEvent` throws while handling "finished", the successful run is counted as a failure.

I haven't committed anything.