I've written the review to `REVIEW.md`. **I wouldn't merge PR 482 as it is.** The four blocking problems, most important first:

1. **SQL injection in search** (`adminhub/search.py:11-15`): a crafted `q` read the table definitions, and a name like `O'Brien` crashes the search.
2. **Audit failures are silently ignored** (`adminhub/audit.py:10-16`): with the audit table missing, bulk deactivation still succeeded and logged nothing.
3. **Single deactivation isn't audited** (`adminhub/users.py:47-52`), although the description says compliance wants every deactivation logged.
4. **The page count is wrong** (`adminhub/api.py:37`): with 30 users it reports 1 page, so the pager would hide 5 of them.

One more to know about even though it isn't in the blocking group: sending `ids="23"` to bulk deactivation deactivates users 2 and 3.

The patch applied in a scratch clone and its tests passed (28 passed), so the tests don't catch these. The review marks the points that come from reading the code rather than running it. I couldn't check whether the web layer sets `actor` from the logged-in session; if it doesn't, callers can put someone else's name in the audit log.

The only file I added to your repo is `REVIEW.md`. I didn't change the PR's code or add tests to it.