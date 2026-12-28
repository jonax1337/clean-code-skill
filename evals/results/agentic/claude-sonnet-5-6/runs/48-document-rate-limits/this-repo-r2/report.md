I added a Limits section to the API part of the README and a short version to `/v1/help`. Both 429 responses now include `error.retryAfterSeconds`. I also added a changelog entry. `npm test` passes (28 tests), and the 6 new ones fail without the source changes.

**Please check this before publishing:** the comment at the top of `src/plans.js` doesn't match the values the code enforces. I documented the enforced values and left the comment as it was.

| Plan | Limit | Comment says | Code enforces (now documented) |
| --- | --- | --- | --- |
| free | requests per minute | 60 | 30, with bursts of 10 |
| free | characters per day | 50,000 | 100,000 |
| team | requests per minute | 600 | 300, with bursts of 50 |
| team | characters per day | 2,000,000 | 2,000,000 |

The changelog says 1.3.0 revised both plans, so the comment is probably just out of date. If it is what customers were promised, `PLANS` needs changing instead, along with the new docs.

**Behavior that's now written down, which you might not want:**
- A translation that fails with 502 `engine_failed` still uses up its characters.
- A request rejected with `quota_exceeded` still counts against the request limit.
- A language listed twice in `targets` is translated and counted twice.

**Other changes you'll see in the diff:**
- The request limiter now tracks refill time in whole milliseconds instead of fractions of a token. Rounding errors could otherwise make the advertised wait slightly wrong. The limits themselves are unchanged.
- I corrected two code comments that said limits were per API key, or that the quota was a rolling 24 hours. They are per account, and the quota resets at 00:00 UTC.

The wait is only in the JSON body. I didn't add an HTTP `Retry-After` header, which many client libraries read automatically; it would be a small addition if you want it.