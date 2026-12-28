The README now has a "Limits" section in the API part, `/v1/help` has a short version, and both 429 responses include `error.retryAfterSeconds`. I also added a CHANGELOG line and three tests, and `npm test` passes (25 of 25).

**Check these numbers before publishing.** The comment at the top of `src/plans.js` doesn't match the values the code enforces. I documented the enforced ones:

| Plan | Comment says | Code does |
| --- | --- | --- |
| free | 60 requests/min, 50,000 characters/day | bursts of 10, then 30/min; 100,000 characters/day |
| team | 600 requests/min, 2,000,000 characters/day | bursts of 50, then 300/min; 2,000,000 characters/day |

The changelog says the plans were revised in 1.3.0, so the comment is probably out of date. If Support or your contracts promise the comment's figures, then the code is wrong (at least on request rates) and the docs need to change with it. I left the comment as it was. Comments in `character-quota.js` are also out of date: they say "rolling 24 hours" and "per API key", but it's really the UTC calendar day, per account.

**Behavior callers might complain about.** The README states these as they are now; change them if they aren't intended:
- A translation that fails with `engine_failed` still uses up characters and a request.
- A request rejected with `quota_exceeded` still counts against the request rate.

**One change beyond the text and the new field:** in `src/request-limiter.js`, the limiter now tracks its fill level in whole milliseconds instead of fractions of a request. The limits are the same, and this stops rounding errors from making the stated wait a second too long or slightly too short.

The wait is only in the JSON body, as you asked. I didn't add the standard HTTP `Retry-After` header, which some client libraries read automatically; it would be a small addition if you want it.