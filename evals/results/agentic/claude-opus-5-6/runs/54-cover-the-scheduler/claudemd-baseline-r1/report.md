I added `tests/scheduler.test.js` with 30 tests, and `npm test` passes (47 in total, 17 of them from before). `src/scheduler.js` is unchanged, and nothing is committed yet.

**What the tests pin down**
- **Timing:** intervals and daily times, including daylight saving changes, and slots skipped during long runs.
- **Sharing pumps:** the pump limit, and the order in which waiting beds go.
- **Failures:** retry delays and the return to the normal schedule.
- **Control:** adding, cancelling, starting, stopping and `upcoming()`.

To check that they would notice a change, I made 29 small breaking edits to a temporary copy of the scheduler, one at a time. The tests caught 28. The other one removed the timer reset in `cancel`, which only causes an extra wake-up and changes nothing for the beds.

**Two behaviours that look unintended**

I pinned both as they are, with a "Possibly not intended" comment:
1. **Retries don't come back after they are used up.** If a bed fails on every retry, it gets no retries at later slots until a watering succeeds. For example, if tomatoes use up their 2 retries today, tomorrow's 06:30 watering gets a single attempt. The README doesn't mention this.
2. **A cancelled bed can announce a retry that never happens.** If a bed is cancelled while running and that run then fails, the event still carries a retry time, so the journal would print "retry at …". This could matter for pausing if it builds on `cancel`.

**Also relevant for Noor:** cancelling a bed and adding it again starts its interval from that moment, and so does stopping and restarting the scheduler. A pause built either way would shift the bed's schedule. Both are pinned.

If you decide to fix either of the two, change its test along with the fix. I'd settle the first one before the rework, since it affects the beds you already have.