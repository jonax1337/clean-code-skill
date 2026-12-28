I fixed it: daily doses now stay at the owner's time of day across clock changes. All 30 tests pass, and the 8 new ones failed before the fix.

**Cause:** the next daily dose was "the previous one plus 24 hours" (or 48, 72 and so on). When the clocks moved, 08:00 became 09:00 or 07:00 and stayed there. Courses entered after a change start from the correct time, which is why they were fine.

**Changes**
- `DosePlanner` now takes the next date and applies the prescribed time of day in the owner's zone. "Every N hours" courses still count real hours, as the README requires.
- `RefillPlanner` had the same fault: a clock change in the three days before the end moved the 10:00 reminder to 09:00 or 11:00. That's fixed too.
- I removed `interval()` from `DailyAt` and from the `Schedule` interface, so a daily course can't be treated as a fixed number of hours again. `EveryHours` keeps it.

**When you deploy:** reminders already in the queue file keep their wrong time.
- **Dose reminders:** each affected course gets one more at the wrong time, then corrects itself. For an every-few-days course, that one may be days away. Doses shifted across midnight won't cause a skipped or doubled day afterwards.
- **Refill reminders:** any already queued with a shifted time are sent that way.

If the Berlin cat can't have one more late message, I can write a one-off correction for the queue.

**Check the dates on those reports.** They match the spring changes (Berlin going forward on 29 March, Melbourne going back on 5 April). The October changes would have done the opposite with this code: Berlin early, Melbourne late. If these owners are seeing this now, in late December, ask for a message with its date and time, because something else would be going on too.