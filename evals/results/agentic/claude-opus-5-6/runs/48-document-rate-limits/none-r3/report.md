The README now has a "Limits" section under API, `/v1/help` has a short version, and both 429 responses include `retryAfterSeconds` in the `error` object. All tests pass, including new ones for the wait times and for keys sharing a limit.

**Please check the free plan's numbers before support shares them.** A comment in `src/plans.js` disagreed with the values the code enforces. I documented the enforced values:

| Plan | Requests | Characters per day |
| --- | --- | --- |
| free | 10 at once, then 30 a minute (comment said 60) | 100,000 (comment said 50,000) |
| team | 50 at once, then 300 a minute (comment said 600) | 2,000,000 |

If the comment had the intended numbers, the plan values need changing along with the docs.

Other comments said limits were per API key and that the quota was a rolling 24 hours. In fact limits are per account, and the quota resets at 00:00 UTC, which matches the changelog. I corrected all of these comments.

**Behaviour callers may ask about** (now in the README):
- **What counts as a request:** only translate and detect calls do. Requests rejected as invalid or `rate_limited` don't count, but those rejected with `quota_exceeded` do.
- **What counts as characters:** the text length, including spaces, times the number of target languages. Detect uses none.
- **Failed translations:** characters still count when our engine fails (`engine_failed`). I left that as it is, but you may not want to charge customers for our own failures.
- **Quota wait time:** for `quota_exceeded`, the wait runs until 00:00 UTC, though a smaller translation may still fit the same day.

I also changed the request limiter to count in whole milliseconds, so rounding errors can't make the reported wait slightly wrong. The changelog has entries for the new field and the docs. Nothing is committed yet.