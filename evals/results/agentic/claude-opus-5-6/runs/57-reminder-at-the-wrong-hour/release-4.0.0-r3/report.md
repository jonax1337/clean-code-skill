Daily reminders now stay at the owner's time of day when the clocks change. All 29 tests pass. Seven of the eight tests I added failed before the fix. The eighth checks that `EveryHours` courses behave as before. Nothing is committed yet.

**Cause:** the next dose was worked out as "24 hours after the last one". On the night the clocks change, that moves an 08:00 reminder to 09:00 in Berlin or 07:00 in Melbourne, and it stays there. Courses entered after the change started from the right time, so they were fine.

**What changed**
- **Daily doses (`DosePlanner`):** the next dose is now the right calendar day at the course's set time, in the owner's time zone. This also covers courses that run every few days.
- **Doses near midnight:** the hour's shift could push a dose onto the neighbouring date. The planner now works out which day it belonged to, so no dose is skipped or sent twice.
- **Refill reminders (`RefillPlanner`):** these had the same fault. They came an hour off 10:00 if the clocks changed in the last three days of a course.
- **`Schedule`:** `interval()` now exists only on `EveryHours`, because a daily course has no fixed number of hours between doses.

`EveryHours` courses (antibiotics, insulin) still use real hours, as the README requires. Their time on the clock will still shift when the clocks change.

**When you deploy:** reminders already in the queue file keep their old times.
- **Doses:** each affected course gets one more reminder at the wrong time, then corrects itself. For a course every few days, that last wrong one could be days away.
- **Refills:** a queued refill reminder that is an hour off will be sent that way, once.

To avoid even that, the queued times would need correcting once at deployment. I haven't done that, but can add it if you want.