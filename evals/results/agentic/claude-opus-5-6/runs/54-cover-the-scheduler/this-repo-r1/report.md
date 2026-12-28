I added `tests/scheduler.test.js` with 45 tests that pin down what the scheduler does today. `src/scheduler.js` is unchanged. `npm test` passes: 62 tests, 17 of them from before.

**What's covered**
- **Timing:** intervals, and daily times including both daylight saving changes.
- **Several beds:** the `pumps` limit, priorities, and the order when beds wait for a pump.
- **Failures:** retries and their waiting times.
- **Control:** `upcoming`, `cancel`, `start`/`stop`/restart, and the exact events and error messages.

**Do they notice changes?** I made 40 small deliberate changes to a scratch copy of the scheduler. The tests now catch 38. The other two don't change when jobs run: one leaves an unneeded timer after `cancel`, the other starts a waiting job through a zero-delay timer.

**For Noor: behaviour that looks unintended**

These are pinned as they work now, so fixing one will turn a test red:
1. **Retries don't come back after a bad day.** Once a bed has used up its retries, it gets none at its next regular times until a watering succeeds. If tomatoes fail all their tries today, tomorrow gets a single attempt. The README's "how often a failed watering is tried again" suggests otherwise. The test has a comment saying this.
2. **The log can announce a retry that never happens.** If a watering fails after `stop()` (Ctrl+C), the event still says "retry at …". The same applies if the bed was cancelled during that run, but no test covers that case.

These two are not pinned, because I wouldn't want to lock them in:

3. **Pausing by `cancel` and adding the bed again is risky.** If the bed is being watered at that moment, a second run of the same bed can start alongside the first when there is more than one pump. The first run would then close the valve on the second. Adding it again also restarts its interval from that moment (this part is tested).
4. **An error thrown inside `onEvent` causes trouble.** On "started", it's an unhandled rejection and the job blocks its pump slot for good. On "finished", a successful run is also reported as failed.

**Question for you or Noor:** is the retry behaviour in point 1 intended? If not, fix it separately before the rework, so the two changes don't get mixed up.