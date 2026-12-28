Daily reminders now stay at the owner's time of day when the clocks change. **Reminders already queued at the wrong time aren't corrected, though:** an affected course sends one more at the wrong hour after you deploy, then goes back to normal.

**Cause:** the next dose was worked out as "previous dose plus 24 hours per day". After a clock change, every later dose was an hour off: late in Berlin, early in Melbourne. New courses were fine because the first dose is calculated from the owner's own clock.

**What changed**
- **Daily doses** (`DosePlanner.java`): the next dose is now the right calendar day at the course's set time, in the owner's time zone. This covers "every few days" courses too.
- **Doses near midnight:** a queued reminder that slipped into the neighbouring day (23:30 sent at 00:30, or the reverse) won't cause a skipped or doubled dose.
- **Refill reminders** (`RefillPlanner.java`): these had the same bug. If the clocks changed in the three days before the last day, they came at 09:00 or 11:00 instead of 10:00.
- **Clean-up** (`Schedule.java`): I removed `interval()` from daily schedules, since the 24-hour assumption came from there. Hourly schedules keep it.

**Tests:** all 33 pass. I added 12; 11 of them failed before the fix. The other one confirms that "every N hours" courses still count real hours, as the README requires.

**Before you deploy**
- **Daily courses:** the one remaining wrong reminder is the next one due, so for a course every 30 days it could be weeks away.
- **Refill reminders:** each course has only one, set when the course starts. Any already queued at the wrong hour will go out up to an hour off.
- **To avoid both:** correct the times in the queue file while the service is stopped. I can write a one-off script for that if you want it.
- **The Melbourne clinic:** check that their courses are daily. "Every N hours" courses are meant to shift on the wall clock when the clocks change, so those reminders will still arrive an hour early.