Daily doses now stay at the time the owner set when the clocks change, including in Berlin and Melbourne. All 27 tests pass, 6 of them new. Nothing is committed yet.

**Cause:** the next daily dose was worked out as the last one plus 24 hours. The days the clocks change are 23 or 25 hours long, so every dose after that was an hour late in Berlin and an hour early in Melbourne. Courses entered afterwards were fine because the first dose was always calculated correctly.

**What changed**
- **Daily and every-few-days courses** (`DosePlanner.java`): the next dose is now counted in calendar days from the start of the course, at the owner's set time.
- **Refill reminders** (`RefillPlanner.java`): these had the same fault if the clocks changed in the last three days of a course. They now arrive at 10:00.
- **"Every N hours" courses:** these still go by real hours, as the README requires for insulin and antibiotics. Their time on the clock will still shift by an hour when the clocks change, which is intended.

**After you deploy**
- **One more wrong reminder per affected course:** the next dose already in the queue still has the wrong time. Once it is sent, the course goes back to the right time without re-entering it. This also works for doses that had shifted past midnight, with none skipped or doubled.
- **Every-few-days courses take longer:** that last wrong reminder could be days away. To avoid it, correct the time on that course's `DOSE` line in the queue file while the service is stopped.
- **Refill reminders already in the queue** keep their old time, so a few may still arrive an hour off.
- **Late-evening courses may have missed their final dose:** if the shift pushed a dose past midnight on the last day, the old code dropped it. This only affects doses set between 23:00 and midnight where the clocks went forward. The fix can't bring those back, so check any that ended recently.