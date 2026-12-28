I added 34 tests for the scheduler in `tests/scheduler.test.js`, and `npm test` passes with all 51. I didn't change any source code.

**What they pin down**
- interval and daily timing, including both daylight saving changes
- sharing the pumps: priority, waiting order and skipped slots
- retry delays, events, cancel, start and stop
- your four beds: the exact valve commands for the morning, and the number of runs over a day

To check that the tests notice changes, I broke a copy of the scheduler in 19 different ways, and they caught every one.

**Two behaviours that look like bugs**

The tests pin both as they are today, marked "Current behavior".

1. **Retries don't come back after a bed gives up.** The failure count is only reset by a successful run. Once `seedlings`, `tomatoes` or `cucumbers` has used up its retries, each later slot gets a single attempt until one succeeds. For the daily beds, that can mean no retries the next day.
2. **A daily time skipped by the spring clock change is late for two days.** A 02:30 job runs at 03:30 on the day of the change, and again at 03:30 the day after. Your 06:30 beds aren't affected.

If you want either one fixed, I'd do it separately from the pause rework and update its test with the fix.

**For Noor**
- **Stop and start isn't a pause:** `start()` after `stop()` restarts every interval from that moment and drops pending retries. Building a single-bed pause the same way would shift that bed's watering times.
- **Cancel and re-add can overlap:** if a bed is cancelled while being watered and added again, a second run can start on the same valve when there is more than one pump. Your plan has one pump, so this can't happen now. No test covers this case.
- **The bed tests use a copy of the plan:** editing `greenhouse.json` won't break them, and they won't reflect the edit either.