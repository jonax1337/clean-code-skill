I would not merge PR 482 as it is. The full review is in `REVIEW.md`. These four findings block it:

1. **SQL injection in search** (`adminhub/search.py:13`): the search term is pasted into the SQL. A crafted search returned the contents of the audit log, and searching for `O'Brien` raises an error.
2. **Audit failures are hidden** (`adminhub/audit.py:15`): if writing the audit entry fails, the error is swallowed. The user is still deactivated and the response is 200, with no trace in the log.
3. **Wrong page count** (`adminhub/api.py:37`): `pages` rounds down, so 26 users at 25 per page gives 1 page and 5 users gives 0. The console's pager can't reach the last users.
4. **Single deactivations aren't audited** (`adminhub/users.py:47`): the description says compliance wants every deactivation logged, but the existing `deactivate_user` still writes nothing.

The first three are small fixes. The fourth needs an `actor` passed in, so callers may have to change.

The review also covers:
- **Audit accuracy:** entries are written for unknown, duplicate and already inactive users.
- **Bad parameters:** invalid input raises an exception instead of returning 400.
- **Search paging:** `search` ignores `per_page` and returns no page information.
- **Minor points:** the README is out of date, and there is an unused import.

**Question for dana:** does the web layer set `actor` from the logged-in session? If the client can send it, audit entries can be forged, and this repo doesn't show which it is.

I applied the patch to a temporary copy, where all 28 tests pass as the PR says, so the tests don't catch any of this. I reproduced all four blockers there. `REVIEW.md` is the only change in your repo, and it isn't committed.