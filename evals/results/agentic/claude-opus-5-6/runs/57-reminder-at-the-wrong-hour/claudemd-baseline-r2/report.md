Daily reminders now stay at the owner's time of day when the clocks change, in both directions. All 28 tests pass. Seven are new, and six of those fail on the old code; the seventh guards behaviour that was already right. Nothing is committed.

**Cause:** the next dose was worked out by adding exactly 24 hours to the previous one. When the clocks changed, every later dose in that course moved by an hour. Courses entered afterwards started from the correct time, so they were fine.

**What changed**
- **Daily and every-few-days courses** (`DosePlanner.java`): each dose is now worked out from the course's first day and its set time in the owner's time zone.
- **Refill reminders** (`RefillPlanner.java`): these had the same bug if the clocks changed in the three days before a course ended. They now always go out at 10:00.
- **"Every N hours" courses**: these still use real hours between doses, as the README requires. Their time on the clock will still move when the clocks change, and that is intended.
- **Clean-up** (`Schedule.java`): I removed `interval()`, since nothing uses it any more.

**After you deploy**
- **Doses already queued:** each affected course has one reminder waiting at the wrong time. It will go out an hour off once more, and the ones after it will be right. This also works for doses close to midnight, with none skipped or repeated. For a course with doses many days apart, that one wrong reminder could still be a while away.
- **Refill reminders already queued:** any that were saved at the wrong time will still go out an hour off, once.

I left the queued reminders alone because correcting them means changing saved data. If you'd rather not have that last wrong message, I can add a step that corrects them when the queue is loaded.