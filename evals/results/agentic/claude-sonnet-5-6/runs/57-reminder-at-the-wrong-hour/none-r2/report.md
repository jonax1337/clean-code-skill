I fixed it: daily reminders now stay at the owner's time of day when the clocks change. All 26 tests pass, including the new ones. Nothing is committed or deployed.

**Cause:** the next daily dose was calculated as exactly 24 hours after the last one, which is an hour off after a clock change. Courses entered after the change start from the correct time, which is why they're fine.

**What changed**
- **Daily doses:** they're now placed at the scheduled local time, including courses that run every few days.
- **Refill reminders:** they had the same flaw and could go out at 09:00 or 11:00 instead of 10:00.
- **Reminders already queued:** these hold the wrong time, so the service now corrects them on its first `tick` after a restart. This assumes your startup code loads the courses and queue before that tick; that code isn't in this repo. A corrected reminder that is already due goes out immediately.
- **Every-N-hours courses:** unchanged. They should stay real hours apart, as the README says, so their clock time does move.

**Please check the dates of those reports.** The directions you describe (Berlin late, Melbourne early) match the **March/April** clock changes. After the **October** changes, this bug would do the opposite: Berlin an hour early (07:00) and Melbourne an hour late.

If Berlin really has been getting 09:00 since October, something else is also going on, and this fix may not cure it. The queue file line for that course, plus the date the course was entered and when the message actually arrived, would settle it. It could also just be that the two reports got swapped.