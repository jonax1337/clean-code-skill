I fixed the clock-change bug: daily doses now stay at the owner's chosen time. All 30 tests pass, including 9 new ones, several of which failed before the fix. Nothing is committed.

**Cause:** `DosePlanner` scheduled the next daily dose exactly 24 hours after the last one (or several times 24 for "every N days"), so a clock change moved it by an hour for the rest of the course.

**Changes:**
- **Daily doses:** the next one is now worked out from the calendar date and the course's time of day.
- **Refill reminders:** these had the same fault and could arrive at 09:00 or 11:00 instead of 10:00.
- **Every-N-hours courses:** unchanged, since the README says those are real hours.

**Check the Berlin and Melbourne reports, because their direction doesn't match the latest clock changes.** With the old code:

| Clock change | Berlin 08:00 arrives | Melbourne arrives |
|---|---|---|
| March/April 2026 | 09:00 (late) | an hour early |
| October 2026 (most recent) | 07:00 (early) | an hour late |

What you described matches March/April exactly. If these are current complaints, either the directions got swapped in the retelling or something else is also shifting the times, such as the server that runs the scheduler or how messages are delivered. A real message with its arrival time and the matching line from the queue file would settle it.

**After you deploy:**
- **One more wrong dose reminder:** reminders already in the queue file keep their old times. Each affected course gets one more at the wrong time, then corrects itself.
- **Queued refill reminders:** any that are already off by an hour will still be sent that way.
- **If that isn't acceptable:** for a thyroid tablet or similar, you may prefer to correct the queued times once before restarting. I can write that step if you like.