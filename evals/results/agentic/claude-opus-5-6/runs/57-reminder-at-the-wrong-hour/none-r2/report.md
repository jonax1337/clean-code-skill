Daily reminders now stay at the owner's chosen time when the clocks change. All 26 tests pass, including new ones for Berlin and Melbourne. I haven't committed anything.

**Cause:** each daily dose was scheduled exactly 24 hours after the previous one. When the clocks moved, every later dose moved with them. That's why Berlin's came an hour late and Melbourne's an hour early, while courses entered after the change were fine.

**What changed**
- **Daily and every-few-days courses** (`DosePlanner.java`): the next dose is now worked out from calendar days since the course began, at the set time in the owner's time zone.
- **Refill reminders** (`RefillPlanner.java`): these had the same bug, so one could miss 10:00 if the clocks changed in the last three days of a course. That's fixed too.
- **"Every N hours" courses:** these still use real hours, as the README requires for medicines like insulin. Their clock times will still shift when the clocks change, and that's intentional.

**After you deploy**
- **One more wrong dose reminder:** each affected course already has its next reminder saved in the queue file at the wrong time. That one will still go out an hour off, and the ones after it will be right. For an "every 3 days" course, the correction can take up to three days. No dose is skipped or repeated, even for times near midnight.
- **Refill reminders already in the queue** keep their old time, so a few may arrive an hour off.

To avoid that last wrong message, you could correct the affected `DOSE` lines in the queue file while the service is stopped. The times there are in UTC.