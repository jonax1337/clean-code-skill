Daily reminders now stay at the owner's time of day when the clocks change, so the Berlin cat's tablets go back to 08:00 and Melbourne is no longer an hour early. All 28 tests pass. Six of the seven tests I added fail on the old code; the seventh guards the hourly courses, which already behaved correctly.

**Cause:** the next dose was calculated as the previous one plus exactly 24 hours per day. After a clock change, every later dose was therefore an hour off. Courses entered after the change started from the right time, so they were fine.

**Changes**
- **Daily doses** (`DosePlanner.java`): each next dose now comes from the course's own days and time of day in the owner's time zone. Existing courses correct themselves, without skipping or repeating a dose even if the wrong hour had pushed a reminder past midnight.
- **Refill reminders** (`RefillPlanner.java`): these had the same bug. If the clocks changed in the last three days of a course, the 10:00 reminder was an hour off.
- **"Every N hours" courses**: these still go by real hours, as the README requires for antibiotics and insulin. Their time on the clock does shift by an hour after a change, and that is intended.
- **Cleanup** (`Schedule.java`): I removed `interval()`, which nothing uses any more.

**After you deploy:** reminders already waiting in the queue file keep their old time.
- **Doses:** each affected course sends one more reminder at the wrong hour, then is right from the next dose on. For a course with doses every few days, that last wrong one may be days away.
- **Refills:** one already queued at the wrong hour will still go out then.

To avoid that last wrong reminder, you could correct the affected lines in the queue file while the service is stopped. I haven't committed anything.