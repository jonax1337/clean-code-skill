I added `tests/scheduler.test.js` with 43 tests that pin down what the scheduler does today. `npm test` passes (60 tests in total), and `src/scheduler.js` is unchanged. Nothing is committed yet.

**What's covered**
- **Timing:** intervals, skipped slots after long runs, and daily times, including clock changes.
- **Order:** the pump limit, priorities, and which waiting bed goes first.
- **Failures:** retries and how long they wait.
- **Control:** adding, cancelling, stopping and restarting jobs, and what `upcoming()` lists.

To check that the tests notice changes, I broke a copy of the scheduler in about 30 ways. They caught every one except a change that makes no difference to behaviour. The new tests also pass in UTC, New York and Kolkata time.

**Two behaviours that look unintended**

I pinned both as they are and marked them "Possibly unintended" in the test file:
1. **Retries don't come back after a bad cycle.** Once a bed has used up its retries, it gets none at its next regular waterings until one succeeds. The README says `retries` is "how often a failed watering is tried again", which reads as per watering. This affects seedlings, tomatoes and cucumbers in your current plan.
2. **Cancelling and re-adding a bed while it's being watered can overlap.** The new job doesn't know about the old run, so with two or more pumps the same bed can be watered twice at once. Your current plan has one pump, so it can't happen there.

**For Noor**
- The second one matters if pausing is built as cancel and re-add. That would also restart the bed's interval and forget its failure count.
- `cancel` and `stop` both let a watering in progress finish. Pausing will need its own decision on that.

**Not covered:** what happens if the `onEvent` callback itself throws. In the app, that callback only writes log lines.

Should the retry behaviour stay as it is? If not, I'd fix it separately before the rework, so the two changes don't get mixed up.