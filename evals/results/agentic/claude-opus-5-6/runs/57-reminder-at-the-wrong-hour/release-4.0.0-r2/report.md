Daily doses now stay at the owner's time of day when the clocks change. **Each course that has already shifted will still send one more reminder at the wrong time**, because that reminder is already in the queue. All 30 tests pass; 8 of the 9 I added fail on the old code, and the ninth guards behaviour that was already right.

**Cause:** the next dose was worked out as the previous one plus 24 hours. When the clocks moved, 08:00 in Berlin became 09:00 and stayed there, and Melbourne went an hour early.

**What changed**
- **Daily doses** (`DosePlanner`): the next dose is now the right calendar day at the prescribed time, in the owner's time zone. A dose at 02:30 that gets moved on the night of the change goes back to 02:30 the next day.
- **Refill reminders** (`RefillPlanner`): these had the same fault when the clocks changed in the last three days of a course. They now go out at 10:00.
- **`Schedule.interval()`**: this now exists only for "every N hours" courses, so daily courses can't pick up the 24-hour calculation again.

"Every N hours" courses still use real hours, as the README requires. Their time on the clock therefore does shift when the clocks change, so check that the Melbourne course is a daily one.

**After you deploy**
- **Doses:** courses correct themselves after that one wrong reminder. For an "every N days" course, it could be up to N days away. Doses near midnight that shifted onto the wrong date recover without skipping or repeating a day.
- **Refills:** one already queued at the wrong hour will go out at that hour, since each is only sent once.

To avoid that last wrong reminder, you could correct the times in the queue file while the service is stopped. I didn't add an automatic correction, because the code that loads the file at startup isn't in this repo. Nothing is committed yet.