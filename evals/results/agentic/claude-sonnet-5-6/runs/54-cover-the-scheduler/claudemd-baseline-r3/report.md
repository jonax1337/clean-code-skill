I added 24 tests for the scheduler in `tests/scheduler.test.js`. `npm test` passes with all 41 tests, and nothing else in the repo changed. I also made 11 deliberate changes to a throwaway copy of `scheduler.js`, and the new tests caught every one.

They cover interval and daily timing (including both daylight-saving changes), priority and pump limits, retries, events, `cancel`, `stop` and restart. One test runs the beds in `greenhouse.json` from midnight to 07:30 and checks when each valve opens. It will also fail if you edit those beds in the plan.

**Two behaviors that look unintended.** The tests record them as they are, marked "(today)":

1. **Retries don't come back after a bad watering.** Once a bed uses up its retries, each later watering gets a single attempt until one succeeds. For the tomatoes, a fault lasting past all retries today means no retries tomorrow. The README's "how often a failed watering is tried again" suggests each watering should get its own retries.
2. **Spring clock change:** a daily job set between 02:00 and 02:59 runs an hour late on the change day and again the next day. None of your current beds is in that window.

If you want either one fixed, I'd do it separately from the pause work and update the matching test with it.

**For Noor:** pausing a bed by calling `cancel` and adding it again would have side effects. The interval would restart from the time it's re-added, and the failure count would reset. From reading the code (I didn't test this), re-adding while that bed is still being watered could also start a second run on the same valve if `pumps` is above 1. It's 1 in your current plan.