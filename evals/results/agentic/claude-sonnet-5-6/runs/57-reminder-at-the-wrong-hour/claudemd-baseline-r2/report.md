I've fixed it: daily reminders now stay at the owner's chosen time when the clocks change. All 29 tests pass with `java tools/RunTests.java`, including the new ones.

**Cause:** the next daily dose was worked out as the previous one plus 24 hours per day. On a clock-change night that moves the wall-clock time by an hour, and it stays moved. That's why courses entered after the change were fine.

**Changes**
- **Daily doses** (`DosePlanner`): the next dose is now the set time on the next scheduled date.
- **Refill reminders** (`RefillPlanner`): these had the same fault and could arrive at 09:00 or 11:00 instead of 10:00.
- **Already queued reminders** (`ReminderService.tick`): wrong times restored from the queue file are corrected before anything is sent, so affected owners don't need their courses re-entered. If you deploy between the correct time and the late one (08:00 and 09:00 in Berlin), that reminder goes out immediately.

"Every N hours" courses are unchanged. The README says those count real hours, so their clock time is meant to shift. If any of the complaints are about one of those, it's expected behaviour.

**Please check when these reports date from.** Berlin late and Melbourne early matches the March and April clock changes. After the October changes, this fault would do the opposite: Berlin early and Melbourne late. If owners are seeing what you described *now*, in late December, something else is also going on, such as the server's clock or an old queue file. In that case, send me a few lines of the queue file and the affected courses.

One rare case isn't recovered: for a dose time within an hour of midnight, the old calculation could have dropped a course's last dose altogether. Nothing is left in the queue to correct, so check any such course that is ending soon.

Nothing is committed yet.