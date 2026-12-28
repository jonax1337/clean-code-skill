The README now has a "Limits" section in the API part, `/v1/help` has a short version, and both 429 errors (`rate_limited` and `quota_exceeded`) return `error.retryAfterSeconds`. I added a changelog line and three tests, and `npm test` passes (25 of 25).

**Check these numbers before publishing.** I documented what the code enforces, but the comment at the top of `src/plans.js` says otherwise:

| | Enforced (now documented) | The comment says |
| --- | --- | --- |
| Free, sustained requests | 30 per minute (burst of 10) | 60 per minute |
| Team, sustained requests | 300 per minute (burst of 50) | 600 per minute |
| Free, characters per day | 100,000 | 50,000 |
| Team, characters per day | 2,000,000 | 2,000,000 |

If the comment is what customers were promised, the values in `PLANS` need to change, along with the README and help text. If the code is right, the comment should be corrected. I left it as it is.

**Behavior support may be asked about**, all described in the README:
- A request rejected with `quota_exceeded` still uses up one of your requests.
- A translation that fails with `engine_failed` still costs its characters. You might want to change that rather than just document it.

**One change beyond what you asked:** the request limiter now counts in whole milliseconds. With the old fractions, someone who retried while waiting could still be rejected once the wait was over. The plan limits are unchanged.

Two other code comments are also out of date. `src/character-quota.js` says usage is counted per API key over a rolling 24 hours, but it is per account and resets at 00:00 UTC. `src/request-limiter.js` also says "per API key".