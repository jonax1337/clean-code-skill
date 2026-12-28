I added `tests/scheduler.test.js` with 31 tests that pin what the scheduler does today. `npm test` passes, 48 of 48, and nothing else in the repo changed.

They cover interval and daily timing (including daylight saving), pumps and priority, retries, `cancel`, `stop` and restart, and the events. One test runs a copy of your current four beds through a day and checks every start time, so a shift in existing watering shows up there.

To check that the tests catch changes, I broke the scheduler in 13 ways on purpose. One got through (a restart planning from the old start time), so I fixed that test and confirmed it now fails. Another, a daily job counting "now" as still due, makes the test run hang instead of failing cleanly. If `npm test` hangs during the rework, look there.

**Behavior Noor should know about.** The tests pin these as they are, although some look unintended:

- **Retries stay used up.** The failure count only resets after a success. Once a bed has used all its retries, later waterings get none until one works, even after a restart. The README's "how often a failed watering is tried again" suggests retries per watering.
- **Spring clock change:** a daily time of 02:30 runs at 03:30 on the change day and again the day after. None of your current beds is affected.
- **Cancel during a run:** if that run then fails, the log announces a retry that never happens.
- **Cancel doesn't stop water:** the run in progress finishes and keeps its pump until then. This matters for pausing if a paused bed should close its valve at once.

If Noor changes any of these deliberately, the matching test will fail and should be updated along with the change.