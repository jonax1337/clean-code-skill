I added `tests/scheduler.test.js` with 33 tests of what the scheduler does today. `npm test` now shows 50 passing, 0 failing (17 before). I didn't change any source files, and the new file isn't committed.

**What's covered**
- **Your current beds:** a copy of the plan in `greenhouse.json` runs from 06:00 to 12:05 on a fake clock, and every valve open and close time is checked. If the rework shifts any of them, this test fails.
- **Scheduling rules:** interval and daily timing (including both daylight saving changes), priority and pump limits, retries, `cancel`, `start`/`stop`, `upcoming()` and the events.

To check that the tests notice changes, I broke the scheduler on purpose in 14 ways, on a throwaway copy. None of those versions passed, though some made the run hang instead of reporting a clean failure. If `npm test` hangs during the rework, suspect the scheduler.

**Probably a bug, worth deciding on before next week**

Once a bed has used up its retries, it **gets no more retries until a watering succeeds**. The failure count is only reset on success. For example, if tomatoes fail all their attempts today and the board is still failing tomorrow, they get one attempt tomorrow instead of three. This can affect seedlings, tomatoes and cucumbers.

The test `after the retries are used up, later slots are not retried until a run succeeds` pins this current behaviour. If you fix it, that test should fail and be updated.

**For Noor, if pausing is built on `cancel` and adding the job again**
- An interval bed would start counting again from the moment it's added back, so its watering times would move.
- With two or more pumps, the re-added job can start while the cancelled run is still going, on the same valve. There's a test showing the overlap. Your plan has one pump, so it can't happen there today.