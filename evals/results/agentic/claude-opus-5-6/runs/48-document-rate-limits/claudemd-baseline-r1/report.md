The README now has a "Limits" section under API, `/v1/help` has a short version, and every 429 response includes `error.retryAfterSeconds`. All 31 tests pass, 9 of them new.

**Please check before publishing:** the comment in `src/plans.js` disagrees with what the code enforces. I documented the enforced values and left that file alone.

| Plan | Comment in `plans.js` | Enforced and documented |
| --- | --- | --- |
| Free | 60 requests/min, 50,000 characters/day | burst of 10, then 30/min; 100,000 characters/day |
| Team | 600 requests/min, 2,000,000 characters/day | burst of 50, then 300/min; 2,000,000 characters/day |

If the enforced values are right, the comment just needs correcting. If the comment is right, the plan values, README and help text all need to change.

**What the docs now tell callers**
- **Shared limits:** they apply to the whole account, so all its keys share them.
- **Requests:** only translate and detect calls count. A translation refused for being over the daily quota still counts as a request.
- **Characters:** a translation uses the text length times the number of targets. Detect uses none.
- **Failed translations:** if the engine fails (502), the characters are still used up. I confirmed that this happens. Support may get questions about it.
- **Reset:** the daily count starts over at 00:00 UTC, while requests become available again gradually.

**What changed in the code**
- **Wait times:** for `rate_limited`, the wait is until the next request is available. For `quota_exceeded`, it is until 00:00 UTC.
- **Request limiter:** it now counts in whole milliseconds, so rounding errors can't cause a refusal after the stated wait. The limits themselves are unchanged.
- **Comments:** I corrected two in the limiter and quota files that wrongly said "per API key" and "rolling 24 hours".
- **Changelog:** I added the new entries under "Unreleased".

Nothing is committed yet.