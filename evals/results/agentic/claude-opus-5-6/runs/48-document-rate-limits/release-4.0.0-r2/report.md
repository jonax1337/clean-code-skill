The README's API part now has a "Limits" section, `/v1/help` has a short version, and every 429 carries `error.retryAfterSeconds`. All 30 tests pass, 8 of them new. Nothing is committed.

**Please check the numbers.** The old comment in `src/plans.js` didn't match what the code enforces. I documented the enforced values and removed the numbers from the comment:

| Plan | Old comment | Enforced and now documented |
| --- | --- | --- |
| free | 60 requests/min, 50,000 characters/day | 10 at once, then 30/min; 100,000 characters/day |
| team | 600 requests/min, 2,000,000 characters/day | 50 at once, then 300/min; 2,000,000 characters/day |

If the comment was what you intended, `PLANS` needs to change, and the docs with it. I also corrected two comments that said limits apply per API key and over a rolling 24 hours. They apply per account and per UTC calendar day.

**What the docs tell callers**
- **Requests:** only translate and detect calls count.
- **Characters:** a translation uses its text length times the number of targets.
- **Reset:** characters start over at 00:00 UTC, while requests come back one at a time.
- **Failed calls:** a translation that ends in `engine_failed` still uses its request and characters. One rejected with `quota_exceeded` still uses a request. That is how the code already worked, but support may get asked about it.

**How long `retryAfterSeconds` says to wait**
- **`rate_limited`:** the time until the next request is available, which is 1–2 s on free and 1 s on team.
- **`quota_exceeded`:** the time until 00:00 UTC. The README adds that a smaller translation may still fit before then.

The request limiter now counts in whole milliseconds instead of fractions, so rounding can't reject a caller who waited exactly as told. The limits themselves haven't changed.

I also added two changelog lines, and a test that fails if the help text's burst size or daily characters stop matching `PLANS`. The README numbers and the refill rates have no such check.

Counters live in memory, so a gateway restart resets everyone's usage. I left that out of the caller docs.