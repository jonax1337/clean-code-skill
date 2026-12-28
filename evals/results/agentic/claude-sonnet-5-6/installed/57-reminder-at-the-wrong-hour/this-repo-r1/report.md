I've fixed it: daily courses now stay at the owner's time of day when the clocks change. All 27 tests pass, including the new clock-change tests; before the fix, the ones for daily doses and refills failed. Nothing is committed.

**Cause:** the next dose was calculated as the previous one plus 24 hours (or 48, and so on), so after a clock change it landed an hour off and stayed there. It's now "the same time, N calendar days later" (`DosePlanner.java`). Refill reminders had the same fault and could arrive at 09:00 or 11:00 instead of 10:00, so I fixed that too. I also removed `Schedule.interval()`, which was what made the fixed-length day easy to use.

**After you deploy**
- **One more wrong message:** reminders already in the queue file keep their old time. Each affected course gets one more dose reminder at the wrong time, then goes back to normal. This also holds for doses near midnight, without skipping or repeating a day. Queued refill reminders keep their old time too.
- **Hourly courses:** "every N hours" courses still shift by an hour on the clock. That's intended, as the README says those are real hours. Check that the Melbourne clinic's course isn't one of these.

**Check the dates on those two reports.** Berlin running late and Melbourne running early is what the old code would do after the **March and April** changes. After the October changes it would do the reverse: Berlin early, Melbourne late.

If the Berlin owner really is still getting 09:00 now, in December, this bug doesn't explain it. In that case, send me that course's line from the queue file and its start date. For an 08:00 dose in Berlin in winter, the line should show `07:00:00Z`.