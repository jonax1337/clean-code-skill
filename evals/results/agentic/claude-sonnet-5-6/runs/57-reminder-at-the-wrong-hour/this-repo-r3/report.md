I've fixed it. Daily courses now stay at the owner's time of day when the clocks change. All 29 tests pass, and the 7 that failed before the fix are among the new ones.

**Cause:** each daily dose was calculated as the previous one plus 24 hours, so after a clock change every later dose was an hour off. Courses entered after the change started from the correct time, which is why they looked fine.

**Changes:**
- **Daily doses** (`DosePlanner`): the next dose is now the next scheduled date at the course's time of day. "Every N hours" courses still count real hours, as the README requires.
- **Refill reminders** (`RefillPlanner`): these had the same mistake and could arrive at 09:00 or 11:00 instead of 10:00. They're fixed too.
- **Cleanup** (`Schedule`): I removed `interval()` from daily schedules, since a fixed duration was what caused this. It remains on `EveryHours`.

**When you deploy:**
- **Dose reminders already in the queue** will go out once more at the wrong time, then correct themselves. You don't need to edit the queue file or re-enter courses. This also works for doses near midnight, without skipping or repeating a day.
- **Refill reminders already in the queue** keep their old time, so an affected one will still arrive an hour off.

If the Berlin and Melbourne owners can't have even one more wrong dose reminder, their queued entries would need correcting before the restart.

**Check the dates on those reports:** Berlin running late and Melbourne early matches the March and April 2026 clock changes. The October changes would push each the opposite way. If either owner saw this for the first time recently, after the October changes, send me the course details and the queue line, because this bug wouldn't explain it.