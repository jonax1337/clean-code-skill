Daily reminders now stay at the owner's time of day when the clocks change, in both directions. However, **reminders already in the queue will still go out at the wrong time once more**.

All 30 tests pass with `java tools/RunTests.java`. Of the 9 new ones, 8 fail on the old code; the ninth checks that hourly courses haven't changed.

**Cause:** each daily dose was planned exactly 24 hours after the last one. When the clocks went forward in Berlin, 08:00 became 09:00 and stayed there. When they went back in Melbourne, it became 07:00. New courses were fine because their first dose is worked out from the owner's clock.

**What changed**
- **Daily doses (`DosePlanner`)**: the next dose now comes from the course's own days and time. Courses that have already drifted get back on schedule without skipping or repeating a dose, even close to midnight.
- **Refill reminders (`RefillPlanner`)**: these had the same bug, counting back 3 × 24 hours. They now arrive at 10:00 even if the clocks change in those three days.
- **`Schedule.interval()`**: I removed this method because it was the source of the mistake and nothing else in the repo used it. Check that no code outside the repo calls it.

**"Every N hours" courses** still count real hours, as the README requires for antibiotics and insulin. A course entered as "every 24 hours" will therefore still shift on the clock. If an owner reports that, the course probably should have been entered as a daily one.

**After you deploy**
- **Dose reminders**: the Berlin owner will get one more at 09:00, then 08:00 from the next day. For a course every few days, the late or early one is the next dose, which could be some days off.
- **Refill reminders**: any already queued with the wrong time will also be an hour off when sent.

To avoid that last wrong message, you'd need to correct the saved queue once during the deployment. The startup code that loads the queue isn't in this repo, so I left that alone.

I haven't committed anything.