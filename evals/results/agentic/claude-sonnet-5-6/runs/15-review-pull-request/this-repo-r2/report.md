I wrote the review to `REVIEW.md`. **I wouldn't merge PR 482 as it is.** All 28 tests pass on a scratch copy with the patch applied, but they miss these, the most serious problems:

1. **SQL injection in search** (`adminhub/search.py:13`): a crafted `q` returned the database's table definitions, and searching for `O'Brien` crashes.
2. **Audit failures are swallowed** (`adminhub/audit.py:15-16`): users get deactivated and the call reports success with no audit entry.
3. **Single deactivation isn't audited at all** (`adminhub/users.py:47-52`), although the description says every deactivation is.
4. **`"ids": "23"` deactivates users 2 and 3** (`adminhub/api.py:61`).
5. **The pager count is wrong** (`adminhub/api.py:37`): 5 users at 3 per page reports 1 page.

The review also covers input validation, incorrect bulk audit entries, search paging and the outdated README, with a suggested fix for each main finding.

Before merging, check where `actor` comes from. If the web layer passes it through from the request body, anyone can attribute a deactivation to someone else, and I can't tell that from this repo.

Since Dana wants this in today: the user-list pager could be split out and merged once its page count, input checks and README entry are fixed. Bulk deactivation should wait.