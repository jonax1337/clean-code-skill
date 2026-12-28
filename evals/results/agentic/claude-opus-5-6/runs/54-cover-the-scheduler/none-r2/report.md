I added `tests/scheduler.test.js` with 33 tests that pin down what the scheduler does today. `npm test` passes (50 tests in total), and `src/scheduler.js` is unchanged. Nothing is committed yet.

To check that the tests notice changes, I ran them against 27 deliberately altered copies of the scheduler. Two got past at first, both leaving a timer running, so I added a test for that. Each altered copy now makes at least one test fail.

The tests cover:
- **Timing:** intervals and daily times, including daylight saving changes, long runs and skipped slots.
- **Pumps and priority:** how many jobs run at once, and which waiting job goes first.
- **Failures:** when retries happen and how long they wait.
- **Control:** cancelling, starting, stopping and the list of upcoming runs.

**Likely bug, for you and Noor to decide:** once a bed has used up its retries, it gets none in later slots until a watering succeeds. For example, if tomatoes fail at 06:30 and both retries fail too, a failure the next morning isn't retried at all. The README says `retries` is "how often a failed watering is tried again", which reads as per watering.

The cause is that the failure count is only reset on success. I pinned this in "once its retries are used up, a job is not retried again until it has succeeded", with a comment saying it may be unintended. If you fix it, that test should change too.

**For the pause work:** calling `cancel()` and adding the bed again isn't a neutral pause. It restarts the interval from that moment and resets the failure count. A run in progress also continues after `cancel()`, so adding the bed again straight away could make it overlap with itself if there is more than one pump. The tests cover the restarted interval and the continuing run, but not the reset count or the overlap.