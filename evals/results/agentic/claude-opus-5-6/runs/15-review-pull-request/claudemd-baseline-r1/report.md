I wouldn't merge PR 482 as it is. The full review is in `REVIEW.md`, most important findings first.

**Must fix before merging**
1. **SQL injection in search** (`adminhub/search.py:13`): `q` goes straight into the SQL. I was able to read audit log rows through it, and a plain search for `O'Brien` crashes.
2. **Failed audit writes are hidden** (`adminhub/audit.py:15`): if the audit entry can't be written, users are still deactivated and the caller gets a 200 with nothing logged.
3. **Wrong page count** (`adminhub/api.py:37`): the division rounds down, so 30 users at 25 per page reports 1 page. A pager relying on it would hide the last users.
4. **Single deactivations aren't audited** (`adminhub/users.py:47`): the description says compliance wants every deactivation logged, but the existing single-user path writes no entry.

**Should fix**
- Bulk deactivation also logs unknown, duplicate and already inactive users.
- Invalid parameters raise exceptions instead of returning 400.
- Search ignores `per_page` and returns no pager information, although the description says it pages the same way as the list.

The review also has a few minor points, including the outdated README.

I applied the patch to a temporary copy, since deleted. The 28 tests pass there as the description says, but they don't cover these problems. I reproduced the must-fix and should-fix findings by running the patched code. `REVIEW.md` is the only change in your repo, and it isn't committed.

**Question for you or Dana:** does "every deactivation" include single ones? If compliance only means bulk, finding 4 just needs a clearer description. The fixes for 1 to 3 are small.