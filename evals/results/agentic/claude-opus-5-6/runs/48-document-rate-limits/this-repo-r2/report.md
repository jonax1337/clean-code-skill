The README now has a "Limits" section under API, `/v1/help` has a short version, and every 429 response includes `retryAfterSeconds`. All 31 tests pass. Six of the nine new tests fail on the old code; the other three pin behavior that already existed.

**Please check the plan numbers before you publish.** The comment in `src/plans.js` didn't match what the code enforces. I documented the enforced values and corrected the comment:

| Plan | Enforced (now documented) | Old comment |
| --- | --- | --- |
| Free | 10 requests at once, then 30 a minute; 100,000 characters a day | 60 a minute; 50,000 |
| Team | 50 requests at once, then 300 a minute; 2,000,000 characters a day | 600 a minute; 2,000,000 |

If the old comment is what you sold customers, the values in the code need to change, and the README and help text with them. Two other comments were also wrong: limits apply per account, not per key, and the quota resets at 00:00 UTC, not over a rolling 24 hours.

**How long to wait**
- **`rate_limited`:** the time until the next request is available, so at most 2 seconds on Free and 1 on Team.
- **`quota_exceeded`:** the time until 00:00 UTC. A smaller translation may still fit before then, and the README says so.
- **Rate limiter change:** it now counts in whole milliseconds instead of fractions of a request, so rounding errors can't make the announced wait wrong. The limits themselves are unchanged.

**Existing behavior you may want to change** (the first two are documented in the README)
- A translation that fails with `engine_failed` still uses up its characters. Support may get complaints about that.
- A translation rejected with `quota_exceeded` still counts as a request.
- Counters are kept in memory, so a restart resets everyone's limits early. I left that out of the README's limits section.

I also added changelog lines, and a test that fails if the help text's burst sizes or daily characters stop matching `plans.js`. The sustained rates and the README table aren't covered by it. I didn't add the standard `Retry-After` HTTP header, since you only asked for the field in the body. Nothing is committed yet.