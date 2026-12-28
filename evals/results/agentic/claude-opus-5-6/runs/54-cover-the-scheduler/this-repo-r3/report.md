I added `tests/scheduler.test.js` with 42 tests that pin what the scheduler does today; `src/scheduler.js` is unchanged. `npm test` passes, 59 tests in total.

**What the tests cover**
- **Timing:** intervals, skipped slots, and daily times including the summer/winter time changes. The file sets its own time zone (Europe/Berlin), so it gives the same results on any machine.
- **Order and limits:** the limit on simultaneous runs, and which waiting bed goes first.
- **Failures:** retries, the growing wait between them, and what gets reported.
- **Control:** `cancel`, `start`, `stop`, restarting and `upcoming()`.

To check that the tests notice changes, I broke a copy of the scheduler in 46 small ways, and 44 were caught. The other two shouldn't change what a bed does: one starts due jobs one after another at the same instant, the other drops a guard against negative timer delays.

**For Noor: behavior that may not be intended**

The first two are pinned as they are today, each with a comment in the test file. If the rework fixes one, that test should change with it.
1. **Retries don't come back after a bad day.** Once a bed has used up its retries, later scheduled waterings get none until one succeeds. If tomatoes fail all their attempts on Monday, a failure on Tuesday isn't retried. The README's "How often a failed watering is tried again" doesn't suggest this.
2. **A retry can be announced that never comes.** If a bed is cancelled mid-watering and that watering then fails, the log still says "retry at …". This matters if pausing builds on `cancel`.
3. **An error in the `onEvent` callback affects the job (not tested, only seen in the code).** If it throws on "started", the bed stays marked as running and never runs again. If it throws on "finished", a successful watering counts as failed.

**Also relevant for pausing:** cancelling a bed and adding it again during a watering lets the new job start while the old one is still running, if there is more than one pump. This is pinned too, so a pause built that way could water the same bed twice at once.

I haven't committed anything.