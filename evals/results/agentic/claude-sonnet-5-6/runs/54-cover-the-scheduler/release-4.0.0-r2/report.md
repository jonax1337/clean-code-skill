I added `tests/scheduler.test.js`, so Noor has a baseline before the rework. `npm test` passes with 47 tests, including the ones you already had. I didn't change any source files.

**What's pinned**
- **Timing:** interval and daily scheduling, including skipped slots and both daylight saving changes for a 06:30 job.
- **Pumps:** the concurrency limit, and which waiting bed goes first.
- **Failures:** retry delays, giving up, and the events reported.
- **Control:** `start`, `stop`, restart, `cancel` and `upcoming`.
- **Your current beds:** a 7.5-hour run through the config, controller and scheduler, checking when each valve opens. It uses a copy of the beds from `greenhouse.json`, so editing the plan won't break it.

To check that the tests notice changes, I broke the scheduler on purpose in various ways and then restored it. The valid changes were all caught in the end. One initially wasn't (resetting the failure count on restart), so I extended the restart test.

**Check this before the rework: it may be a bug**

Once a bed has used up its retries, it gets **no more retries until a watering succeeds**. For example, if the tomatoes fail all three attempts one morning and fail again the next day, there is only one attempt that day. A stop and start within the same process doesn't reset this either.

I pinned it as it is, in a test whose name starts with "current behavior, possibly a bug". If you decide to fix it, update that test along with the fix, and check the restart test too.

**For Noor**
- A restart currently counts intervals from the new start time and drops any pending retry. Pausing a single bed shouldn't necessarily be built the same way, because what resuming should do is a decision to make.
- The tests set the time zone to `Europe/Berlin`, so daily times give the same results on every machine.
- Not covered: timers firing late (for example after the computer sleeps), an `onEvent` handler that throws, re-adding a cancelled job while its old run is still going, and daily times that fall inside the skipped or repeated hour.