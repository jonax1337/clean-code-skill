Daily reminders now stay at the owner's time of day when the clocks change, so the Berlin cat's tablets are back to 08:00. **Reminders already waiting in the queue still have the old time, though, so each affected course will send one more wrong reminder** before it corrects itself.

All 28 tests pass with `java tools/RunTests.java`. Six of the seven I added failed before the fix; the seventh checks that hourly schedules haven't changed.

**Cause:** "every day" was calculated as 24 real hours after the previous dose. After a clock change, every later dose was an hour off, late in Berlin and early in Melbourne. Courses entered afterwards were fine because their first dose was worked out from the new time.

**What changed**
- **Daily doses (`DosePlanner`):** the next dose is now the right calendar day at the prescribed time. This also covers doses close to midnight, so none is skipped or sent twice.
- **Refill reminders (`RefillPlanner`):** these had the same bug, landing at 09:00 or 11:00 instead of 10:00 if the clocks changed in the three days before the course ended.
- **`Schedule`:** I removed `interval()` from the interface and from `DailyAt`, since a fixed length is what caused the bug. It remains on `EveryHours`.

**Left alone:** `EveryHours` courses (antibiotics, insulin) still go by real hours, so their clock times do shift when the clocks change. The README says this is intended.

**After you deploy**
- **Every-few-days courses:** the one remaining wrong reminder may be days away.
- **Refill reminders:** any already queued with the wrong time will go out an hour off, because each is sent only once.

To avoid those last wrong reminders, you could correct the affected `DOSE` and `REFILL` lines in the queue file while the service is stopped. The times there are in UTC. I didn't add an automatic correction because the code that loads the queue at startup isn't in this repo. If you show me where that happens, I can add it.