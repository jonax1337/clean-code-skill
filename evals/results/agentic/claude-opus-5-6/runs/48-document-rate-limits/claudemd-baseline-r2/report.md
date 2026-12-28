The README's API part now has a "Limits" section, `/v1/help` has a short version, and every 429 response includes `error.retryAfterSeconds`. `npm test` passes (27 tests, 5 of them new). In a separate simulation of about 3,800 rate-limited requests, waiting the stated time was always enough.

**What I documented**

| Plan | Requests | Characters per day |
| --- | --- | --- |
| Free | 30 per minute, bursts of 10 | 100,000 |
| Team | 300 per minute, bursts of 50 | 2,000,000 |

- **Who shares them:** limits apply to the account, so production and staging keys draw on the same allowance.
- **What counts:** only translate and detect count as requests. A translation uses its text length times the number of targets.
- **When it starts over:** requests refill continuously, and characters reset at 00:00 UTC.
- **How long to wait:** for `rate_limited`, `retryAfterSeconds` runs until the next request is available. For `quota_exceeded`, it runs until 00:00 UTC, though a smaller translation may still fit before then.

I also added two lines to the changelog.

**Please check**
- **Plan numbers:** the comment in `src/plans.js` promises different limits from the ones the code enforces. It says Free gets 60 requests per minute and 50,000 characters, and Team gets 600 requests per minute. I documented the enforced values, so please confirm those are the intended ones before publishing.
- **Other outdated comments:** `src/request-limiter.js` and `src/character-quota.js` say "per API key", and the latter also says "rolling window of 24 hours". The code and changelog say per account and calendar day. I left all three comments as they are, but they should be corrected.
- **Failed translations use up quota:** if the engine fails (502), the request and its characters still count. The README says so, but you may prefer to refund them.