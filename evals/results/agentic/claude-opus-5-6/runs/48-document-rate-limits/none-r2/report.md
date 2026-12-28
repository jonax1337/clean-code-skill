The README's API part now has a "Limits" section, `/v1/help` has a short version, and every 429 response includes `retryAfterSeconds` in the `error` object. All tests pass, including new ones for the wait times and the help text. Nothing is committed yet.

**Please check the numbers before you publish.** The comment in `src/plans.js` didn't match the limits the code enforces. I documented what the code does:

| Plan | Requests, as enforced | Characters per day, as enforced | Old comment |
| --- | --- | --- | --- |
| Free | burst of 10, then 30 per minute | 100,000 | 60 per minute, 50,000 |
| Team | burst of 50, then 300 per minute | 2,000,000 | 600 per minute, 2,000,000 |

The changelog says the plans were revised in 1.3.0, so the comment was probably left over from before that. I removed it, and also corrected comments that said limits were per API key and the quota was a rolling 24 hours. If the old numbers were the intended ones, the code needs changing, along with the README and help text.

**What the README now tells callers**
- **Shared limits:** all keys of an account share the same limits, so staging traffic uses up production's allowance.
- **What counts:** only translate and detect calls count as requests. Characters are the text length times the number of targets.
- **When it starts over:** the character count resets at 00:00 UTC. The request allowance refills steadily instead of resetting.
- **Less obvious cases:** a translation that fails with `engine_failed` still uses its characters, and a call rejected with `quota_exceeded` still counts as a request.

**How the wait is calculated**
- **`rate_limited`:** the wait is until the next single request is allowed. I changed the request limiter to count in whole milliseconds, so rounding can't make the reported wait too short.
- **`quota_exceeded`:** the wait is until midnight UTC, though a smaller translation may still fit before then.

I also added two lines to the changelog under "Unreleased".