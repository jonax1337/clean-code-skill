I fixed it: "daily at" doses now stay at the owner's clock time across clock changes. All 26 tests pass, including the new ones for Berlin and Melbourne.

**Cause:** the next dose was worked out as the previous one plus 24 hours (or 48, and so on). After a clock change, that lands an hour off on the wall clock, and stays there.

**Changes:**
- `DosePlanner.java`: daily courses now count calendar days and then use the scheduled time on that date. "Every N hours" courses still count real hours, as the README requires.
- `RefillPlanner.java`: this had the same flaw. A refill reminder could arrive at 09:00 or 11:00 instead of 10:00 if the clocks changed in the three days before the course's last day.

**When you deploy:** reminders already in the queue file keep their old times.
- **Doses:** each affected course gets one more reminder at the wrong time, and the ones after it are correct. You don't need to re-enter courses.
- **Refills:** one already queued at the wrong time will still go out at that time.

If that one extra wrong dose reminder matters for medicines like the thyroid tablets, the queue needs correcting when it's loaded. I haven't built that.

**Check when the reports date from:** Berlin getting 09:00 and Melbourne getting reminders early matches the **March and April** clock changes. After the October changes, this bug would do the opposite: Berlin at 07:00 and Melbourne an hour late. If these reports started in October, something else is wrong too, such as the server's time zone data or how the times are being reported. In that case, send me the queue file lines for those two courses and I can check.