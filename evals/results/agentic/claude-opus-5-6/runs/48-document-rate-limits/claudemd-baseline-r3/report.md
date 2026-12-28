The README now has a "Limits" section in its API part, `/v1/help` has a short version, and 429 responses carry `error.retryAfterSeconds`. All 30 tests pass, including 8 new ones for the wait times, the counting rules and the help text's plan numbers.

**Check the free plan numbers first.** The comment in `src/plans.js` doesn't match the values the gateway actually enforces. I documented the enforced values:

| Plan | Burst | Sustained rate | Characters per day | What the comment says |
| --- | --- | --- | --- | --- |
| Free | 10 | 30/min | 100,000 | 60/min and 50,000 |
| Team | 50 | 300/min | 2,000,000 | 600/min and 2,000,000 |

I left that file alone. If the comment is what you meant to offer, the values need changing, and the docs with them. Otherwise the comment just needs updating.

**What the docs now tell callers:**
- **Who shares a limit:** limits apply per account, so all of an account's keys share them.
- **Requests:** only translate and detect count. Requests become available again steadily rather than all at once.
- **Characters:** only translations count, as text length times number of targets. The count starts over at 00:00 UTC.
- **Failed calls:** a request rejected for the daily quota still uses up a request. A translation that fails with `engine_failed` still counts towards both limits, which support may get asked about.

**How the wait is calculated:** for `rate_limited` it is the time until the next request is available, and for `quota_exceeded` the time until 00:00 UTC.

I also corrected two code comments that said limits were per key and the quota ran over a rolling 24 hours, and added changelog lines. Nothing is committed.