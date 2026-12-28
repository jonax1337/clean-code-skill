The limits are now documented in the README and in `/v1/help`. Every 429 now carries `retryAfterSeconds` in the `error` object, in whole seconds, rounded up. All 26 tests pass, including four new ones for the wait times and shared keys.

**Please confirm the free plan's numbers before support shares them.** The comment in `src/plans.js` didn't match the code. I documented what the code enforces and removed the outdated numbers from the comment:

| Plan | Requests: old comment | Requests: enforced now | Characters per day: old comment | Characters per day: enforced now |
| --- | --- | --- | --- | --- |
| Free | 60/min | 30/min, bursts of 10 | 50,000 | 100,000 |
| Team | 600/min | 300/min, bursts of 50 | 2,000,000 | 2,000,000 |

If the old comment was what you intended, the values in `plans.js` need changing, along with the README and help text.

These points in the README are the most likely to answer support questions:
- **Shared limits:** all keys of an account share its limits, so staging traffic uses up production's allowance.
- **What counts:** only translate and detect count as requests. Only translate uses characters: the length of the text times the number of targets.
- **When it starts over:** the character count resets at 00:00 UTC. Requests come back continuously, one every 2 seconds on free and one every 0.2 seconds on team.
- **Failed translations count:** if the translation engine fails (502), the request and its characters are still used up. I documented this but didn't change it; you may want to refund those.

For `quota_exceeded`, the wait runs until 00:00 UTC, though a smaller translation that still fits will work before then.

I also made three small related changes:
- **Rate limiter:** it now counts in whole milliseconds, so rounding can't reject someone who waited exactly as long as they were told.
- **Code comments:** I corrected two that said limits were per key, one of which also said the quota was a rolling 24 hours.
- **Changelog:** both changes are listed under "Unreleased".

Nothing is committed yet.