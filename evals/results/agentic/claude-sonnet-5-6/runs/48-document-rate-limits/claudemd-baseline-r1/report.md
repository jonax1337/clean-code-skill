I added a "Limits" section to the API part of the README and a short version to `/v1/help`, and both 429 responses now include `error.retryAfterSeconds`. `npm test` passes, 27 of 27.

| Plan | Requests at once | Then one more every | Characters per day |
| --- | --- | --- | --- |
| free | 10 | 2 s (30 a minute) | 100,000 |
| team | 50 | 0.2 s (300 a minute) | 2,000,000 |

The daily count starts over at 00:00 UTC, and all keys of an account share both limits.

**Check these before publishing**
- **The numbers:** the comment in `src/plans.js` says free gets 60 requests a minute and 50,000 characters a day, and team gets 600 requests a minute. The code enforces 30, 100,000 and 300, and I documented what the code does. If the comment is what you sell, the code is wrong and so are the new docs.
- **Failed translations:** a request that fails with `engine_failed` still uses up a request and its characters. The README now says so. If that isn't intended, it's better fixed than published.

**Also changed**
- **Rate limiter:** it now counts in whole milliseconds instead of fractions of a request. Without this, rounding errors could reject someone who had waited exactly as long as told. The limits themselves are the same.
- **Changelog and tests:** I added lines under "Unreleased", and tests for the waiting times and the numbers in the help text.

I left the outdated comments alone. Besides the one in `src/plans.js`, `src/character-quota.js` still describes a rolling 24-hour window per API key, but it actually counts per account per UTC day. I can correct both once you've confirmed the numbers.