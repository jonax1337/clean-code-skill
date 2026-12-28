I fixed the clock-change bug: daily courses now stay at the owner's time of day. All 26 tests pass, including 5 new ones that failed before the fix.

**Cause:** `DosePlanner.nextDose` treated "every day at 08:00" as "every 24 hours", so each clock change shifted every later reminder by an hour.

**What changed**
- **Daily and every-few-days courses:** the next dose is now counted in calendar days at the scheduled time.
- **Courses already shifted:** they correct themselves after their next reminder, without skipping a day, even if the shift pushed a dose past midnight.
- **Refill reminders:** `RefillPlanner` had the same mistake and could send at 09:00 or 11:00 instead of 10:00. That's fixed for newly started courses.
- **Every-N-hours courses:** these are unchanged, since the README says they count real hours.

**Before you deploy**
- **One more wrong reminder:** reminders already in the queue file keep their old times. Each affected course, including the Berlin and Melbourne ones, will get one more dose reminder at the wrong time, then be right. Refill reminders already queued will also go out as stored. If one more wrong dose reminder isn't acceptable, correct those lines in the queue file while the service is stopped. I can write a one-off script for that.
- **Check when these reports came in:** Berlin late and Melbourne early matches the March and April 2026 clock changes. After the September and October changes, this bug would do the opposite: Berlin early and Melbourne late. If owners are seeing these times now, in December, check those two courses' queue entries, because something else may also be wrong.

I haven't committed anything.