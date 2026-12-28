I added `tests/scheduler.test.js` with 43 tests that pin down what the scheduler does today. `npm test` passes with all 60 tests, and `src/scheduler.js` is unchanged. Nothing is committed yet.

**What's covered:**
- intervals, and daily times across both clock changes
- the pump limit and the order in which waiting beds go
- retries and events
- `cancel`, `start`/`stop` and `upcoming`
- the defaults

The file sets its own time zone (Europe/Berlin), so the daily tests don't depend on the machine.

**Do they notice changes?** I made 38 small changes to a copy of the scheduler, one at a time, and the tests caught 35. The other three make no difference you could observe through the scheduler, such as an extra wake-up with nothing to do.

**Oddities for you and Noor**

I didn't fix any of these:

1. **Used-up retries don't come back.** Only a successful watering resets the failure count. If seedlings fail once and then use up all 3 retries, later slots get no retries until one succeeds. This looks unintended. It is pinned, with a comment saying so, so fixing it will turn that test red on purpose.
2. **Daily times between 02:00 and 03:00 slip in spring.** A `02:30` bed runs at 03:30 on the day the clocks change, and again the day after. No bed in `greenhouse.json` is affected, so I didn't pin it.
3. **The log can announce a retry that never happens.** If a watering fails after `stop()`, the event still carries a `retryAt`. The tests only pin that no retry follows.

**If pausing is built on the existing methods**
- **`cancel` and adding the bed again:** this restarts its interval from that moment. With more than one pump, the same bed can also run twice at once if the old watering is still going. The interval restart is pinned, the double run isn't.
- **Running beds:** a watering in progress keeps its pump after `cancel` until it finishes. That is pinned too.