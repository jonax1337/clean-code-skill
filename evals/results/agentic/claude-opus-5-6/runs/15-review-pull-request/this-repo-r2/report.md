I wouldn't merge PR 482 as it is. The review is in `REVIEW.md`, with findings by file and line, most important first.

I applied the patch to a scratch copy, and all 28 tests pass there. They miss the problems below, which I reproduced by calling the patched handlers.

**Must fix before merging**
1. **SQL injection in search** (`adminhub/search.py:13`): a crafted `q` read the audit log and the table definitions. An ordinary search for `O'Brien` crashes.
2. **Audit failures are swallowed** (`adminhub/audit.py:15`): if the audit entry can't be written, the user is still deactivated and the response is 200.
3. **Single deactivation isn't audited** (`adminhub/users.py:47`): the description says compliance wants every deactivation in the audit trail, but the existing `deactivate_user` writes nothing.
4. **The page count rounds down** (`adminhub/api.py:37`): 26 users at 25 per page gives `pages: 1`, so the pager hides the last user.

**Should also be fixed in this PR**
- **Wrong audit entries:** bulk deactivation logs duplicate, unknown and already inactive ids as if each had been deactivated.
- **Bad parameters:** these crash or are accepted instead of returning 400. The worst case is `ids="23"`, sent as a string, which deactivates users 2 and 3.
- **Search paging:** search ignores `per_page` and returns no page count.

**To settle before merging**
- **For the console team:** `list_users` without parameters now returns 25 users instead of all of them. Does the current console rely on getting everyone?
- **For Dana:** should an unknown id reject the whole bulk request, or just be reported in the response?

If the console team needs something today, the paged list could ship on its own after a few small fixes. Bulk deactivation should wait until its audit and input problems are fixed.

I only added `REVIEW.md`; it isn't committed.