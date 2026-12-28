I added `tests/scheduler.test.js` with 27 tests, and `src/scheduler.js` is unchanged. `npm test` passes: 44 tests, 17 of them from before.

To check that the tests notice changes, I temporarily broke the scheduler in 29 small ways, such as different retry delays, dropped priorities or shifted slots. The new tests failed each time, and I restored the file afterwards.

**What the tests cover**
- **Timing:** intervals, slots skipped during long runs, and daily times, including across a daylight saving change.
- **Sharing the pump:** the `maxRunning` limit, and the order by priority, then due time, then order added.
- **Failures:** retry delays, and what happens when retries run out.
- **Control:** `cancel`, `start`, `stop` and `upcoming`, plus the events the scheduler reports.
- **Your current beds:** one test copies the four beds from `greenhouse.json` and checks their order when all are due at 06:30. The values are written into the test, so it won't follow later edits to the plan.

**Probably a bug: retries don't come back after an outage**

Once a bed has used up its retries, it gets none at its later waterings until one succeeds. For example, after a long board outage, tomatoes get a single attempt each day instead of three. The README only says `retries` is "how often a failed watering is tried again", so this may not be intended.

I kept today's behavior in its own test, with a comment saying it may not be intended. If you or Noor decide to fix it, that test should change on purpose.

**For the rework**
- **Cancelling and re-adding a bed:** its interval restarts from that moment. If pausing is built that way, the bed's watering times will shift.
- **Not covered:** what happens when the `onEvent` callback itself throws.

I haven't committed anything.