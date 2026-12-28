I wouldn't merge PR 482 as it is. The full review is in `REVIEW.md`, and these three findings should block the merge:

1. **SQL injection in search** (`adminhub/search.py:11-16`): a crafted `q` returned rows from `audit_log`, and a plain search for `O'Brien` crashes.
2. **Lost audit entries** (`adminhub/audit.py:10-16`): database errors are swallowed. With the audit table missing, the user was still deactivated and the call returned 200.
3. **Single deactivation isn't audited** (`adminhub/users.py:47-52`): the description says compliance wants every deactivation logged, but only bulk deactivation does it.

The review also covers problems to fix in the pager and bulk deactivation. For example, `ids="34"` deactivates users 3 and 4, and 5 users at 2 per page reports 2 pages instead of 3.

The 28 tests pass on a scratch copy with the patch applied, but they don't catch these problems. The only change to your repo is the new `REVIEW.md`; I didn't fix any code, so I added no tests.

One thing to ask Dana: does the web layer set `actor` from the logged-in user? If it passes through what the caller sends, anyone can put another name in the audit log. The web layer isn't in this repo, so I couldn't check.