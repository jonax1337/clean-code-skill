The limits are now written up in a "Limits" section in the README, with a short version in `/v1/help`. Every 429 now carries `retryAfterSeconds`. All 32 tests pass; 9 of the 10 new ones fail on the old code, and the tenth only checks that other errors don't get the field.

**Please check the plan numbers before publishing.** The comment in `src/plans.js` contradicted the code. I documented what the code enforces, which fits the changelog's "Revised the free and team plans" in 1.3.0:

| Plan | Requests: old comment | Requests: enforced | Characters per day: old comment | Characters per day: enforced |
| --- | --- | --- | --- | --- |
| free | 60/min | 10 at once, then 30/min | 50,000 | 100,000 |
| team | 600/min | 50 at once, then 300/min | 2,000,000 | 2,000,000 |

If the comment was what you promised customers, the code needs to change instead. I removed its numbers, and corrected two other comments that said limits were per key and used a rolling 24 hours. They are per account and reset at 00:00 UTC.

**How the wait works**
- **`rate_limited`:** the wait runs until the next request is available, so at most 2 seconds on free and 1 on team.
- **`quota_exceeded`:** the wait runs until 00:00 UTC, so 54,000 seconds at 09:00 UTC. A smaller translation may still fit the same day, and the README says so.
- **Request limiter:** it now counts in whole milliseconds instead of fractions. Otherwise, rounding could tell a client that keeps retrying to wait a second too long. The limits themselves are unchanged.

I also added two lines to `CHANGELOG.md`.

**Existing behaviour I documented but didn't change**
- A translation that fails with `engine_failed` still uses up its characters and a request. Customers may well ask support about this one.
- A translation rejected with `quota_exceeded` still counts as a request.
- A language listed twice in `targets` is charged twice.

I didn't add the standard `Retry-After` HTTP header, which many client libraries follow automatically. It would be a small follow-up if you want it.