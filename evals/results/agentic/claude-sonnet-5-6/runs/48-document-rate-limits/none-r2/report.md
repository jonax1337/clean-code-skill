I added a "Limits" section to the API part of the README and a short version to `/v1/help`. Both 429 responses now include `error.retryAfterSeconds`, rounded up. I also added a CHANGELOG line and three tests, and `npm test` passes (25 of 25).

**Check these numbers before publishing.** The comment in `src/plans.js` disagrees with what the code enforces. I documented the enforced values:

| Limit | Documented (enforced) | Comment says |
| --- | --- | --- |
| Free, characters per day | 100,000 | 50,000 |
| Free, sustained requests per minute | 30 | 60 |
| Team, sustained requests per minute | 300 | 600 |

The team plan's 2,000,000 characters per day matches. I left the comment alone, since I can't tell whether it's out of date or the code is wrong. If the comment is what you sell, change the code and the new docs before release.

**Behaviour that customers may question**, now written down in the README:
- **Engine failures:** a translation that fails with `engine_failed` still uses up its characters and a request. If that isn't intended, I'd refund the characters when the engine fails.
- **Over quota:** a request rejected with `quota_exceeded` still counts towards the request limit.

**Other changes:**
- **Rate limiter:** it now counts in whole milliseconds. The limits are the same, but rounding in fractions could have rejected someone who waited exactly as long as told.
- **Stale comments:** two said limits were per API key, and one said the quota used a rolling 24 hours. They now say per account and per calendar day (UTC), which is what the code does.

I put the wait time only in the body, as you asked. A standard `Retry-After` header would be a small addition if you want HTTP clients to back off automatically.