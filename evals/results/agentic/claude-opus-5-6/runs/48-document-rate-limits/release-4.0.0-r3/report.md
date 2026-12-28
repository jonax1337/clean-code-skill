The README now has a "Limits" section in its API part, `/v1/help` has a short version, and both 429 responses include `error.retryAfterSeconds`. `npm test`: 29 passed, 7 of them new. Nothing is committed.

**Please check the numbers before you publish them.** A comment in `src/plans.js` contradicted the limits the code enforces. I documented what the code does:

| Plan | Enforced (now documented) | Old comment |
| --- | --- | --- |
| Free | 30 requests/min, 10 at once, 100,000 characters/day | 60/min, 50,000 characters |
| Team | 300 requests/min, 50 at once, 2,000,000 characters/day | 600/min, 2,000,000 characters |

If the comment was the real intent, the limits in `plans.js` need changing, and the README and help text with them. I removed the wrong numbers from that comment. I also corrected two others that said limits apply per API key and that the quota is a rolling 24 hours. In fact, limits apply per account, and the quota resets at 00:00 UTC.

**What callers might not expect** (all in the README):
- Characters are the text length times the number of targets.
- A translation rejected with `quota_exceeded` still counts as a request.
- A translation that fails with `engine_failed` still uses up its characters. You may want to change that; I left it alone.

**How the wait is worked out**
- **`rate_limited`:** the time until the next request is possible, so 1–2 s on Free and always 1 s on Team.
- **`quota_exceeded`:** the time until 00:00 UTC. A shorter translation may still fit before then.
- **Rounding:** the request limiter now counts in whole milliseconds instead of fractions of a request. Otherwise rounding errors could make the wait slightly wrong. The limits themselves are unchanged.

A new test fails if the plan numbers in the help text stop matching `plans.js`. The README table has no such check. I also added two lines to the changelog.

I didn't add the standard `Retry-After` HTTP header, since you only asked for the field. It could be a useful follow-up, because some HTTP clients act on it automatically.