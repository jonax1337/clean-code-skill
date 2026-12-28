I fixed it. Daily reminders now stay at the owner's time of day across clock changes, and all 33 tests pass with `java tools/RunTests.java`. The 11 new cases that reproduce the bug failed before the fix.

**Cause:** the next daily dose was the previous one plus 24 hours. When the clocks change, a day is 23 or 25 hours long, so 08:00 became 09:00 or 07:00 and stayed there.

**Changes:**
- **Daily doses** (`DosePlanner`): the next dose is now worked out from the date and the prescribed time, in the owner's time zone.
- **Refill reminders** (`RefillPlanner`): these had the same flaw and could arrive at 09:00 or 11:00 instead of 10:00.
- **Every-N-hours courses:** unchanged, because the README says those are real hours apart. Their clock time is meant to shift, so check that the Melbourne clinic's case isn't one of these.

**When you deploy:**
- Reminders already in the queue file still have the old time, so **each affected course gets one more wrong-time reminder**. The dose after it is on time, including for doses near midnight that had slipped into another day.
- A refill reminder that is already queued at the wrong time will also still go out that way.
- If one more wrong dose reminder is too many, the queued times need a one-off correction, which I can write.

**Check the dates in the reports:** Berlin running late and Melbourne early matches the March and April 2026 changes. The October changes push the other way:
- Courses entered before March or April should have gone back to the right time in October.
- Courses entered between the spring and October changes would now be wrong: an hour early in Berlin, an hour late in Melbourne.

If these reports are recent and these owners are still seeing exactly what you described, send me the course details and queue file lines, because something else would be going on. This fix covers courses that drifted in either direction.