I added 39 tests for the scheduler in `tests/scheduler.test.js`, and `npm test` passes (56 in total). `src/scheduler.js` is unchanged, and nothing is committed yet.

They cover:
- intervals and daily times, including both daylight saving changes
- the pump limit and priorities
- retries
- cancelling, starting and stopping
- `upcoming()`

They use the existing `FakeClock`, so nothing really waits. The time zone is fixed in the file, so results don't depend on the machine.

To check that the tests notice changes, I made 31 deliberate breaks to a temporary copy of the scheduler. The final tests catch 30 of them. The one they miss is removing the timer reset in `cancel()`: the leftover timer starts no extra run, but could keep the process alive a little longer.

**Two things look like bugs.** I pinned both as they work today, with "current behavior, probably a bug" in the test names:
1. **Retries don't come back after a bad slot.** Once a bed has used up its retries, later failures get no retries until a watering succeeds. For example, if tomatoes fail all their attempts one morning, they get only one attempt the next day. The README's "How often a failed watering is tried again" suggests each watering should get its own retries.
2. **A retry is announced that never comes.** If a job is cancelled while its run is failing, the log still says "retry at …". This could matter for pausing if Noor builds it on `cancel()`.

**For Noor:**
- If either bug gets fixed, its test should fail and be updated on purpose.
- Some pinned details may be accidental, such as skipping a slot that falls exactly when a run ends. If one of those tests fails, decide whether the change was intended.
- I didn't test what happens when the `onEvent` callback itself throws. From reading the code, an error while reporting "finished" would mark a successful watering as failed, and could trigger a retry.

Do you want the retry bug fixed before the rework starts? It affects the beds you already have, and it would be easier to review on its own.