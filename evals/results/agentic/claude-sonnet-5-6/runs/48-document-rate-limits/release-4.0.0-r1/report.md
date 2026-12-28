I added a "Limits" section to the API part of the README and a short version to `/v1/help`, and both 429 responses now include `error.retryAfterSeconds`. `npm test` passes (27 of 27), and I added a changelog line.

**Please check these numbers before support quotes them.** The comment at the top of `src/plans.js` disagrees with what the code enforces. I documented the enforced values and left that comment as it was:

| | Comment says | Code enforces (now documented) |
|---|---|---|
| Free, characters per day | 50,000 | 100,000 |
| Free, requests per minute | 60 | 30 sustained, bursts of up to 10 |
| Team, requests per minute | 600 | 300 sustained, bursts of up to 50 |

The team daily quota of 2,000,000 matches. If the comment shows what you meant to sell, then the code is wrong, and the README and help text need to change with it. If the code is right, the comment should be corrected.

**Behaviour that customers may question**, documented as it is today:
- A translation that fails in the engine (`engine_failed`) still uses up characters. If that isn't intended, it's worth fixing, and the docs would change too.
- A translation refused with `quota_exceeded` uses no characters, but it does count as a request.

**The wait time:**
- For `rate_limited`, it is the time until the next request is available: at most 2 seconds on free and 1 second on team.
- For `quota_exceeded`, it is the time until 00:00 UTC, even if a smaller translation would still fit now.

**Other code changes:**
- The request limiter now keeps its count in whole milliseconds. With fractions of a request, rounding errors could reject a client that had waited exactly as long as it was told.
- I corrected two outdated code comments: the daily quota is per calendar day, not a rolling 24 hours, and both limits are per account, not per API key.

I didn't add a `Retry-After` HTTP header, since you asked for the field in the body. It would be a small addition if you want standard HTTP clients to back off automatically.