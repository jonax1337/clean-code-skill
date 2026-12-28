I added 30 tests in `tests/scheduler.test.js`, so Noor has a baseline before the rework. `npm test` passes with 47 of 47, and I changed no source files.

**What they cover**
- Interval and daily timing, including both daylight saving changes (the file fixes the zone to `Europe/Berlin`)
- Pumps and priority, retries, `cancel`, `stop` and restart, `upcoming()` and events
- A timeline of your four current beds from 06:00 to just after 12:00, with every valve opening and closing. It uses a copy of `greenhouse.json`, so editing the real plan won't break it.

I broke a temporary copy of the scheduler on purpose in 13 ways, and each was caught after I fixed one restart test. Two of those breaks make the test run hang instead of failing cleanly, so a hanging `npm test` during the rework also means something is wrong.

**Surprising behavior the tests lock in**

These may be bugs. If you fix one, change its test deliberately.
1. **Retries don't reset at the next slot.** Once a bed uses up its retries, later waterings get none until one succeeds. The README's "how often a failed watering is tried again" suggests otherwise. This affects `seedlings`, `tomatoes` and `cucumbers`.
2. **The spring clock change lasts an extra day.** A daily time of 02:30 runs at 03:30 on the changeover day and again the next day. Your current 06:30 beds aren't in the skipped hour.
3. **A pending retry replaces the regular slots.** Slots that pass while it waits are not run.

**For Noor, on pausing**

Building pause as `cancel` and then adding the bed again would restart its interval from that moment and forget its failure count. Also, if the bed is being watered at the time and there is more than one pump, the new job could open the same valve while the old run is still going. The old run would then close it early. You have one pump today, so that can't happen with the current plan.