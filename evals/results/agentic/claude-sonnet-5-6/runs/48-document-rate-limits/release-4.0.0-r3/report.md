I added a "Limits" section to the README's API part and a short version to `/v1/help`. Both kinds of 429 now include `error.retryAfterSeconds`. `npm test` passes, 30 of 30, and I added a `CHANGELOG.md` entry.

| Plan | Requests at once | Then one more every | Characters per day |
| --- | --- | --- | --- |
| free | 10 | 2 s (30 a minute) | 100,000 |
| team | 50 | 0.2 s (300 a minute) | 2,000,000 |

For `rate_limited`, the wait is the time until the next request is allowed, so 1 or 2 seconds. For `quota_exceeded`, it's the time until midnight UTC, which can be up to 86400 seconds.

**Please check before publishing**
- **The numbers:** the comment in `src/plans.js` said free gets 60 requests a minute and 50,000 characters a day, and team 600 requests a minute. The code enforces the table above, so I documented that and corrected the comment. If the old comment is what you sell, the code is wrong and the docs need to change with it.
- **Failed translations are charged:** if the engine fails (502), the characters still count against the day's quota. I documented this as current behaviour. It looks unintended to me and could bring its own support questions; refunding them would be a small separate change.

**Other changes**
- I changed how `src/request-limiter.js` stores a bucket's level, from fractional tokens to milliseconds. The limits are the same, and it avoids rounding errors that could make the announced wait slightly wrong.
- I also fixed comments that said limits were per API key, or that the quota was a rolling 24 hours. Both are per account, and the quota follows the UTC day.

I didn't add the standard `Retry-After` HTTP header, since you asked for the field in the body. Many HTTP clients read the header automatically, so it may be worth adding.