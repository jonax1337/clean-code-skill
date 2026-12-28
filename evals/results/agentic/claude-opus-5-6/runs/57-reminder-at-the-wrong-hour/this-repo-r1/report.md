Daily reminders now stay at the owner's set time when the clocks change. **For courses already running, one more reminder may still come at the wrong time.** All 33 tests pass. Of the 12 I added, 11 failed on the old code; the other checks behaviour that hasn't changed.

**Cause:** each daily dose was scheduled exactly 24 hours (times the number of days) after the previous one. After a clock change, 08:00 became 09:00 in Berlin and 07:00 in Melbourne, and stayed that way. Courses entered later started from the correct time, so they looked fine.

**What changed**
- **Daily doses** (`DosePlanner`): the next dose is now worked out from the calendar day and the set time. It counts days from the course's first day, so a reminder that has slipped past midnight doesn't cause a skipped or doubled dose.
- **Refill reminders** (`RefillPlanner`): these had the same bug. They came at 09:00 or 11:00 instead of 10:00 if the clocks changed in the last three days of the course.
- **Clean-up** (`Schedule`): I removed `interval()`, which nothing uses any more and which was wrong for daily courses.

**After you deploy**
- **Doses:** the next reminder for each affected course is already queued with the wrong time. In Berlin, that means one more at 09:00, then 08:00 from then on. For a course every N days, the wrong one could be days away.
- **Refills:** those already queued at the wrong time stay an hour off, because each is sent only once.
- **Fixing the queue:** I didn't add a repair because the code that loads the queue file at startup isn't in this repo. To avoid that last wrong reminder, correct the times in the queue file while the service is stopped. I can also write a one-off repair step if you tell me where loading happens.

**Not changed:** "every N hours" courses still use real hours, as the README specifies. A course entered as "every 24 hours" will therefore still shift on the clock, so if anyone still reports this problem, check whether theirs was entered that way.