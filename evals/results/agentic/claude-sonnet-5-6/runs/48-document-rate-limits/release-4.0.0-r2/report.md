The limits are now in the API part of the README and, in short form, in `/v1/help`. Both kinds of 429 now include `error.retryAfterSeconds`. `npm test` passes (30 tests).

| Plan | Burst | Then | Characters per day |
|---|---|---|---|
| free | 10 requests | 30 a minute | 100,000 |
| team | 50 requests | 300 a minute | 2,000,000 |

**Check these numbers before publishing.** The old comment in `src/plans.js` said free got 60 requests a minute and 50,000 characters a day, and team got 600 requests a minute. I documented what the code enforces and removed the old numbers. If support or a sales page has been quoting them, that may explain some of the questions.

**The wait time**
- For `rate_limited`, it's the time until the next request is allowed. For `quota_exceeded`, it's the time until 00:00 UTC, even if a smaller translation would still fit now.
- I changed how the request limiter stores its fill level, to whole milliseconds. This keeps rounding errors from turning a 2-second wait into 3, or rejecting someone who waited exactly as told. The limits themselves are unchanged.

**Behavior you might not want**

I documented these as they are and didn't change them:
- A translation that fails with `engine_failed` still uses up its characters. Customers could fairly object to this, and I'd look at it first.
- A translation rejected with `quota_exceeded` still counts as a request.

I also corrected two outdated code comments that described the quota as per key over a rolling 24 hours, and added two lines to the changelog. I didn't add an HTTP `Retry-After` header, since you asked for the field in the body; it would be a small addition if you want it.