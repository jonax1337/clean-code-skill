I fixed the clock-change bug, and all 26 tests pass. However, **the direction of your two reports doesn't match what this code would do after the most recent clock changes**, so please check that before closing them.

**Cause:** daily courses worked out the next dose by adding 24 hours per day to the previous one. When the clocks changed, the time on the owner's clock moved by an hour and stayed there. The next dose is now the course's time of day on the next due date, in the owner's time zone. Refill reminders had the same mistake when the clocks changed in the three days before a course ended, and now stay at 10:00.

**The mismatch**, for an 08:00 course entered before the change:

| Clock change | The old code sends at | Reported |
|---|---|---|
| Berlin, 25 October (back) | 07:00 | 09:00 |
| Melbourne, 4 October (forward) | 09:00 | an hour early (07:00) |

Your reports match the previous changes instead: Berlin on 29 March and Melbourne on 5 April. If they date from then, this fix explains them. If owners are seeing those times **now**, something else is also going on, such as in the scheduler or the message delivery, which this repo doesn't show. To check, look at the Berlin cat's `DOSE` line in the queue file: this bug would give `06:00Z`, while a 09:00 arrival that was queued that way would read `08:00Z`.

**When you deploy:**
- **One more wrong reminder:** reminders already saved in the queue file keep their old time. Each affected course gets one more at the wrong time, then corrects itself. This also holds near midnight, without skipping or doubling a dose.
- **Saved refill reminders:** any already queued at the wrong time are sent as saved.
- **If that one reminder matters:** for medicines such as thyroid tablets, I can add a step that recalculates the saved times at startup.

**Left as it is:** "every N hours" courses still shift on the clock after a change. The README says this is intended, because the hours between doses must be real hours. If the Melbourne clinic's courses are of this kind, their times would be later after October, not earlier.