Daily reminders now stay at the owner's set time when the clocks change, and courses already running an hour off correct themselves. All 34 tests pass. With the old code, 11 of the 13 new tests fail; the other two check `EveryHours` behaviour that was already right.

**Cause:** the next dose was calculated as the last one plus 24 real hours, so the 08:00 Berlin dose moved to 09:00, and Melbourne's moved an hour early. Courses entered after the change started from the correct offset, so they were fine.

**What changed**
- **Daily doses** (`DosePlanner`): the next dose is now the right calendar day at the prescribed time. This covers "every few days" schedules too.
- **Doses near midnight:** a shifted reminder can land on the neighbouring date. The new code works out which day it belonged to, so correcting it neither skips a dose nor sends two an hour apart.
- **Refill reminders** (`RefillPlanner`): these had the same bug. If the clocks changed in the last three days of a course, they were set for 09:00 or 11:00 instead of 10:00.
- **`Schedule.interval()`:** I removed it, because a daily schedule has no fixed length in hours. Nothing else in this repo used it.

`EveryHours` courses (insulin, antibiotics) still use real hours, as the README requires. Their time of day therefore still shifts when the clocks change.

**After you deploy**
- **One more wrong reminder per affected course:** the next dose is already in the queue at the wrong time. It will go out once more an hour off, and the following ones will be right. For an "every 30 days" course, that wrong one could be weeks away.
- **Refill reminders already queued wrong** stay an hour off, but each is only sent once.

If one more wrong reminder isn't acceptable, the queue file needs a one-off correction before restart. The startup code that loads it isn't in this repo, so I left that alone. I can write the correction if you want it.

Nothing is committed yet.