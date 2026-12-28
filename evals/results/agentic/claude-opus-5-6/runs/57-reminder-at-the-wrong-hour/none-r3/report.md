Daily reminders now stay at the owner's set time when the clocks change: 08:00 in Berlin stays 08:00, and Melbourne no longer gets them an hour early. All 26 tests pass, including 5 new ones. Nothing is committed yet.

**Cause:** the next dose was worked out as "24 hours after the last one", so a clock change moved every later dose by an hour. Courses entered after the change were fine because they started from the correct time.

**What changed**
- **Daily and every-few-days courses** (`DosePlanner.java`): each dose is now worked out from the calendar date and the set time, in the owner's time zone.
- **Refill reminders** (`RefillPlanner.java`): these had the same bug. They could arrive at 09:00 or 11:00 instead of 10:00 if the clocks changed in the last three days of a course.
- **"Every N hours" courses**: these still use real hours, so their clock time does move when the clocks change. The README asks for this for medicines like insulin and antibiotics. If the Melbourne clinic's complaint is about one of these, that is intended behaviour.

**After you deploy:** reminders already waiting in the queue file keep their old, wrong time.
- **Doses:** each affected course gets one more mistimed reminder, then corrects itself. For the Berlin cat that means one more 09:00 message. A course dosed every few days may take that many days to correct.
- **Doses just after midnight:** if the wrong reminder now arrives before midnight, the correct one follows an hour later, so the owner could get two reminders for the same dose.
- **Refills:** any already queued with the wrong time will be sent at that time.

To avoid that last round, someone could correct the affected times in the queue file while the service is stopped. I can write a one-off script for that if you want it; it would need access to the course data, because the queue file only holds course ids.