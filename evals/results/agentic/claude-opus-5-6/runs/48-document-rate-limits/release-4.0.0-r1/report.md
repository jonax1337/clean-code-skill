The README now has a "Limits" section in the API part, `/v1/help` has a short version, and every 429 includes `retryAfterSeconds` in the `error` object. `npm test` passes: 30 tests, 8 of them new.

**Please check the plan numbers before publishing.** The comment in `src/plans.js` didn't match the limits the code enforces. I documented what the code does:

| Plan | Comment said | Code enforces |
| ---- | ------------ | ------------- |
| Free | 60 requests/min, 50,000 characters/day | bursts of 10, then 30/min; 100,000 characters/day |
| Team | 600 requests/min, 2,000,000 characters/day | bursts of 50, then 300/min; 2,000,000 characters/day |

If the comment was what you intended, the values in `plans.js` need changing, and the docs with them. I removed the numbers from that comment and corrected two others that said limits apply per API key and that the quota is a rolling 24 hours. Limits are per account, and the quota resets at 00:00 UTC.

**Behaviour support may get asked about** (all in the README):
- Only `translate` and `detect` count as requests.
- Characters are the text length times the number of targets.
- A translation rejected with `quota_exceeded` still uses up a request.
- A translation that fails with `engine_failed` still uses up its characters. I confirmed this by reading the code, not with a test, and left it as is. You may want to reconsider it.

**How long callers are told to wait:**
- **`rate_limited`:** until the next request is available, so 1–2 seconds on Free and 1 on Team.
- **`quota_exceeded`:** until 00:00 UTC. A smaller translation that still fits works before then.

I also changed the request limiter to count in milliseconds instead of fractions of a request. Otherwise, rounding errors could reject a caller who had waited exactly as long as told. The limits themselves are unchanged.

I added both changes to `CHANGELOG.md` under "Unreleased". Nothing is committed yet.