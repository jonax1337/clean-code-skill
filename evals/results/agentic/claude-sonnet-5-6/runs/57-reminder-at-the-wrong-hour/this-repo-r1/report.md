I fixed the clock-change drift, and all 30 tests pass, but **the times you quoted don't match what this bug would do now**. Please check that before telling owners it's solved.

**Cause:** daily doses were scheduled as "previous dose + 24 hours", so they moved by an hour at each clock change. `DosePlanner` now takes the next date and uses the prescribed time in the owner's zone. Refill reminders had the same fault (10:00 could become 09:00 or 11:00), so I fixed `RefillPlanner` too. "Every N hours" courses still count real hours, as the README requires. I also removed `interval()` from the `Schedule` interface, leaving it only on `EveryHours`.

**The mismatch:** Berlin at 09:00 and Melbourne an hour early is what the old code does after the **March and April** changes. After the October changes it gives the opposite: Berlin early and Melbourne late, or correct times for courses entered before the previous change. So either these reports date from around April, or something else is also wrong.

To check, look up the Berlin cat's line in the queue file. Times there are in UTC, and correct for this time of year is `07:00:00Z`:
- **`06:00:00Z` (07:00 in Berlin):** this is the bug I fixed, and the report is out of date.
- **`08:00:00Z` (09:00 in Berlin):** this bug doesn't explain it.
- **`07:00:00Z`, but the message still arrives at 09:00:** the problem is in sending or delivery, such as the scheduler or the SMS provider, which isn't in this repo.

If it's either of the last two, send me the line, the course details and the time the message arrived.

**When you deploy:** reminders already in the queue file keep their old times, so each affected one arrives wrong once more. Following doses go back to the prescribed time, without skipping or doubling a day, even if the drift crossed midnight. If one more wrong dose reminder isn't acceptable, I can write a one-off correction for the queue file.

The changes aren't committed.