I fixed the cause, but **reminders already queued still have the wrong time**. Each affected course will get one more wrong one after you deploy, and the doses after that will be on time.

**Cause:** daily courses got their next dose by adding 24 hours per day to the previous one, so 08:00 moved by an hour when the clocks changed and stayed there.

**Changes**
- `DosePlanner`: the next daily dose now comes from the course's time of day on the next scheduled date, in the owner's time zone. A reminder that has already drifted, even past midnight, leads back to the right time without skipping or repeating a day.
- `RefillPlanner`: it had the same fault, so a refill reminder with a clock change in its three days came at 09:00 or 11:00 instead of 10:00.
- `Schedule`: I removed `interval()`, since treating "every N days" as a fixed duration caused the bug. Nothing else in the repo used it.
- `EveryHours` courses still count real hours, as the README requires.

I added tests for both planners. Before the fix, `java tools/RunTests.java` gave 22 passed and 5 failed; now all 27 pass.

**Before you deploy**
- **Queued reminders:** for a course that runs every few days, that one wrong reminder may be several days away. Refill reminders already queued at the wrong time stay wrong too.
- **Don't re-enter a course with its original first day** to correct it. The first dose would be in the past, and the next ticks would send every dose since then at once.
- **If one more wrong message isn't acceptable**, I can write a one-off correction for the queue file. It needs the course details as well, and I didn't find the startup code that loads them in this repo.

**Check the dates of the reports.** Berlin late and Melbourne early matches the changes in March and April. After the October changes the old code would do the opposite: Berlin early, Melbourne late. The fix covers both directions, but if these reports are about October, something else is also going on, and I'd want to see the timestamps of those messages.