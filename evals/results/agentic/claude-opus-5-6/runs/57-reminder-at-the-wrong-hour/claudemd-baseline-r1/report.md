Daily reminders now stay at the owner's chosen time when the clocks change, so Berlin's 08:00 tablets come at 08:00 again. **Each affected course will still send one more reminder at the wrong time**, because its next dose is already in the queue. The one after that will be right.

**Cause:** the next daily dose was set exactly 24 hours after the last one. When the clocks changed, every later dose moved by an hour. Courses entered after the change started from the right time, so they were fine.

**What changed**
- **Daily and every-few-days courses** (`DosePlanner.java`): the next dose is now worked out from the owner's calendar day and time of day. Doses already queued an hour off get back on schedule without a repeated or skipped dose, even if the error pushed them past midnight.
- **Refill reminders** (`RefillPlanner.java`): these had the same fault, with "three days before" counted as 72 hours. They now arrive at 10:00 local time.
- **Every-X-hours courses**: these behave as before, with real hours between doses as the README requires.
- **Cleanup** (`Schedule.java`): I removed `interval()`, which nothing uses any more and which treated a day as 24 hours.

**Tests:** all 28 pass, including 7 new ones covering Berlin, Melbourne, skipped and repeated times, and reminders already queued an hour off. Six of the new tests fail on the old code. The seventh checks that every-X-hours courses still behave as before.

**Before you deploy**
- **Queued doses:** to avoid that last wrong reminder, correct the `DOSE` times in the queue file while the service is stopped.
- **Queued refill reminders:** each is sent only once, so any already queued an hour off will go out at that time unless you correct it too.

I can write a one-off correction for both, but I'd need to know how the service loads its courses at startup, as that isn't in this repo. Nothing is committed yet.