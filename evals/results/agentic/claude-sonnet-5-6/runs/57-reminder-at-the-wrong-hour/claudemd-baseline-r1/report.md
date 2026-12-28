I fixed it: daily courses now stay at the owner's time of day when the clocks change. All 29 tests pass with `java tools/RunTests.java`, including the new ones. The new dose tests for clock changes and midnight failed before the fix, apart from the hourly one, which checks behaviour that was already right.

**Cause:** "every day" was calculated as "24 hours after the last dose". When the clocks moved, 08:00 became 09:00 or 07:00 and stayed there. Courses entered afterwards started from the correct time, so they looked fine.

**Changes:**
- **Daily and every-few-days doses** (`DosePlanner.java`): the next dose is now set by calendar date and the owner's time of day.
- **Every-N-hours doses:** these still count real hours, as the README requires.
- **Refill reminders** (`RefillPlanner.java`): they had the same fault and could arrive at 09:00 or 11:00 instead of 10:00.
- **Cleanup** (`Schedule.java`): I removed `interval()`, which treated a day as always 24 hours.

**When you deploy:**
- **One more wrong dose reminder:** reminders already in the queue keep their old time. Each affected course gets one more at the wrong time, then returns to normal. This doesn't skip or double a day, even for doses near midnight.
- **Queued refill reminders:** any that were computed wrongly will still go out an hour off.
- **Owners:** you may want to warn the Berlin owner and the Melbourne clinic about that last one. If it matters for the medicine, the queued times would need correcting before restart.

**Please check when those reports came in.** Berlin late and Melbourne early matches the March and April 2026 changes. After the October changes, this fault would push an affected course the other way (Berlin early, not late). If someone is still getting 09:00 in Berlin now, in December, there's a second cause that I haven't found, and I'd want to see that course's line in the queue file.