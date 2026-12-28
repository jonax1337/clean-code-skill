I added `tests/scheduler.test.js` with 40 tests that pin what the scheduler does today; `src/scheduler.js` is unchanged. `npm test` passes: 57 tests, 17 of them from before.

**What's covered**
- **Timing:** interval and daily slots, including daylight saving changes. The file fixes the time zone to Europe/Berlin so results are the same on every machine.
- **Pumps and order:** the limit on simultaneous runs, and which waiting job goes first.
- **Failures:** retries and the waits between them.
- **Control:** `cancel`, `start`, `stop` and `upcoming`, plus the contents of the events.

To check that the tests notice changes, I made 26 small deliberate changes to a copy of the scheduler. The first round missed four, so I added two tests, and now each of the 26 makes at least one test fail.

**Worth deciding before the rework**

The first two look like bugs. I pinned all three as they are, with "current behavior" in the test names, so if you fix one, its test should change too.
1. **Retries don't come back after they run out.** Once a bed has used up its retries, it gets none at later slots until a watering succeeds. If the tomatoes use up both retries one morning, a single failure the next morning means no water until the day after.
2. **The log can announce a retry that never happens.** If a watering fails after its job was cancelled or the scheduler was stopped, the event still has a `retryAt`, so the log says "retry at …".
3. **Cancelling and re-adding a bed while it is being watered can make two runs overlap.** This needs at least two pumps, and your current plan has one. It matters if Noor builds pausing out of `cancel` and `every`/`daily`: both runs would use the same valve, and the first to finish would close it on the other.

**Not covered:** what happens when the `onEvent` listener itself throws. `clock.js`, `cli.js` and `errors.js` have no test files of their own either, though other tests use parts of `clock.js` and `errors.js`.

I haven't committed anything.