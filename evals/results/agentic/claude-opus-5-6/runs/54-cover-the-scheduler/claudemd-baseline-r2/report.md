I added `tests/scheduler.test.js` with 32 tests that pin down what the scheduler does today. `npm test` passes (49 tests in total), and `src/` is unchanged. Nothing is committed yet.

**What's covered**
- **Timing:** intervals and daily times, including the switch to and from daylight saving. Those tests use a fixed Berlin time zone, so they don't depend on the machine's.
- **Sharing pumps:** how many beds run at once, priorities, and who goes first in a tie.
- **Failures:** retries and their delays.
- **Control:** `cancel`, `start`, `stop` and `upcoming`.

To check that the tests notice changes, I made 25 small deliberate changes to a scratch copy of the scheduler. The first round showed gaps, so I added two tests and tightened another. Each of the 25 has now made the tests fail or hang in at least one run.

**Possible bug to decide on before the rework:** once a bed has used up its retries, it gets none in later slots until a watering succeeds. For example, if `seedlings` fails four times in a row, each later slot gets only one attempt, 45 minutes apart. The README describes `retries` as "How often a failed watering is tried again", which sounds like every slot should get them.

I left the code alone and pinned this in "once its retries are used up, a job gets no more of them until a run succeeds", with a comment that it may not be intended. If you fix it, that test should change too.

**Worth telling Noor**
- **Slots missed during a run are skipped, not caught up.** This includes a slot that falls exactly when the run ends.
- **`start` after `stop` restarts the intervals from that moment.** Pausing a single bed will need its own decision on this.
- **Some edge cases aren't pinned:** an `onEvent` callback that throws, re-adding a cancelled bed while its old run is still going, and a run that fails after `cancel` or `stop`. In that last case, the log can still announce a retry that never happens.