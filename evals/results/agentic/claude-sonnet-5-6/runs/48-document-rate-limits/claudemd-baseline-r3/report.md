I added a "Limits" section to the API part of the README and a short version to `/v1/help`, and both kinds of 429 now include `error.retryAfterSeconds`. `npm test` passes 29 of 29 after the last edit.

**Check these numbers before you publish.** The comment at the top of `src/plans.js` disagrees with the settings right below it. I documented what the code enforces:

| Limit | Comment says | Code enforces (documented) |
| --- | --- | --- |
| Free, requests per minute | 60 | 30 sustained, after a burst of 10 |
| Free, characters per day | 50,000 | 100,000 |
| Team, requests per minute | 600 | 300 sustained, after a burst of 50 |
| Team, characters per day | 2,000,000 | 2,000,000 |

If the comment is what you actually promised customers, then the settings are wrong, and the docs need to change with them. I left the comment as it was until you decide.

**Behaviour customers may ask about.** The docs describe these as they work today, but you might not want them:
- A translation that fails with `engine_failed` (502) still uses up its characters and a request.
- A request refused with `quota_exceeded` still uses up a request.

**The retry time**
- For `rate_limited` it's the time until the next request is allowed. For `quota_exceeded` it's the time until 00:00 UTC, although a smaller translation might fit sooner.
- It's only in the JSON body. I didn't add a `Retry-After` header; that would be a small addition if you want HTTP clients to back off on their own.

**Other changes**
- The request limiter now counts in whole milliseconds, so rounding errors can't skew the wait. The limits themselves are unchanged.
- I corrected two outdated code comments: quotas and request limits are per account, not per key, and the quota resets by calendar day rather than over a rolling 24 hours.
- I added a `CHANGELOG.md` entry, and a test that fails if a plan's burst size or daily characters no longer match the help text. It doesn't check the refill rates or the README.