The README's API part now has a "Limits" section, `/v1/help` has a short version, and both 429 responses include `retryAfterSeconds`. `npm test` passes, 29 of 29.

**Please check this before publishing:** the comment at the top of `src/plans.js` doesn't match the values the code enforces. I documented the enforced ones.

| | Comment says | Code enforces (documented) |
|---|---|---|
| Free, requests per minute | 60 | 30 sustained, 10 at once |
| Team, requests per minute | 600 | 300 sustained, 50 at once |
| Free, characters per day | 50,000 | 100,000 |
| Team, characters per day | 2,000,000 | 2,000,000 |

The changelog says the plans were revised in 1.3.0, so the comment is probably out of date, but I can't confirm that from the repo. If the comment is what you actually sell, the code needs changing, as do the new README and help text. I left the comment as it was.

**Behaviour callers might not expect**, now written in the README:
- A translation refused for quota still uses up one request.
- A translation that fails with `engine_failed` still costs its characters. You may want to change that rather than just document it.

**Other changes:**
- **Request limiter:** it now counts in whole milliseconds, with the same limits. This avoids rounding errors rejecting someone who waited exactly as long as they were told.
- **Old comments:** two said limits were per API key, or that the quota was a rolling 24 hours. The code limits per account and resets at 00:00 UTC, so I corrected them.
- **Changelog and tests:** I added the "Unreleased" lines and tests for the wait times and the help text.

There's no HTTP `Retry-After` header, since you asked for the field in the `error` object, and the README says so. I can add the header too if you like.