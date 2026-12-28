I added 33 tests for the scheduler in `tests/scheduler.test.js`. `npm test` now gives 50 passed, 0 failed, and `src/` is unchanged.

**What they cover**
- Interval and daily timing
- Priority and the pump limit
- Retries and their delays
- `cancel`, `start`, `stop` and `upcoming`
- A morning with your four beds and one pump, run through `readPlan` and `scheduleBeds`, with the plan copied into the test so that editing `greenhouse.json` won't break it

I also broke the scheduler on purpose in 10 ways. The first run missed two: one was a gap in the restart test, which I fixed. The other (re-arming the timer instead of waking directly after a run) only shifts the next start by a zero-length timer, so I left it. The other eight made the tests fail or hang.

**Two behaviors that look like bugs**

The tests pin both as they are now, with names starting `current bug:`. If you fix one, update its test on purpose.

1. **Retries don't come back after they're used up.** The failure count only resets on a success. Once a bed has used all its retries, each later watering gets a single attempt until one works. With your plan, tomatoes that fail all three attempts one morning get no retries the next day.
2. **Daylight saving.** A daily time in the skipped spring hour, such as 02:30, runs at 03:30 that day, which is reasonable, but also at 03:30 the *next* day. Your current 06:30 beds aren't affected. These tests use `Europe/Berlin`.

**For Noor, before adding pause**

Pausing by `cancel` and adding the bed again would behave differently from a real pause:
- The interval starts counting from the moment it's added again.
- The failure count is reset.
- If the bed is being watered at that moment, that run still finishes and keeps its pump busy.

`stop` followed by `start` is also worth a look as a model: it drops a pending retry but keeps the failure count. There is a test for that.