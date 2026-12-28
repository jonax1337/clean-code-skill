I added a Limits section to the API part of the README and a short version to `/v1/help`, and both 429 responses now include `error.retryAfterSeconds`. `npm test` passes (27 of 27), and the 5 new tests fail without the source changes.

**Check these numbers before publishing.** The comment in `src/plans.js` disagreed with the code, and I documented what the code enforces:

| | Code (now documented) | Old comment |
|---|---|---|
| Free requests | burst of 10, then 30 per minute | 60 per minute |
| Team requests | burst of 50, then 300 per minute | 600 per minute |
| Free characters per day | 100,000 | 50,000 |

If the old comment was what you actually sell, the code is wrong, and the docs need to change with it. I updated the comment to match the code. I also fixed two others that said limits were per API key over a rolling 24 hours; they are per account and reset at 00:00 UTC.

**The wait times**
- For `rate_limited`, it's the time until the next request is available: at most 2 seconds on free and 1 on team.
- For `quota_exceeded`, it's the time until 00:00 UTC, so it can be nearly 86,400 seconds. A smaller translation may still fit sooner, and the README says so.
- I changed the rate limiter to count in whole milliseconds, so rounding errors can't add a second or make a retry fail after the stated wait. The limits themselves are unchanged.

**Behaviour callers may not expect**

The README states the first two as they work today; you may want to change them:
- A translation that fails with `engine_failed` still uses up its characters.
- A translation rejected for quota still counts as a request.
- Counters are kept in memory, so a restart resets them. I left that out of the Limits section; the top of the README already mentions it.

I didn't add a `Retry-After` HTTP header, since you asked for the field in the body. It would be a small addition if you want client libraries to back off automatically.