I would not merge PR 482 as it is. My review is in `REVIEW.md`. I applied the patch to a temporary copy, since deleted. The suite passes there (28 passed, as Dana says), but it misses the problems below, which I reproduced with a small script.

**Must fix before merging**
1. **SQL injection in search** (`adminhub/search.py:13`): a crafted `q` returned the database schema. An ordinary search for `O'Brien` crashes.
2. **Failed audit writes are ignored** (`adminhub/audit.py:15`): the user is deactivated with a 200 response, but there is no audit entry.
3. **Wrong page count** (`adminhub/api.py:37`): it rounds down, so 26 users at 25 per page shows as 1 page and the last user is hidden.
4. **Audit log doesn't match what changed** (`adminhub/users.py:61`): it logs unknown ids, duplicates and users who were already inactive.

**Should fix**

5. **Invalid parameters raise exceptions instead of returning 400.** `per_page=-1` also gets around the limit of 100 and returns every user.
6. **Search isn't paged as described.** It ignores `per_page` and returns no page information.

**Questions for Dana**
- **Single deactivations:** the existing `deactivate_user` still writes no audit entry, although the description says compliance wants every deactivation logged. Is that covered elsewhere?
- **Who sets `actor`:** does it come from the logged-in session, or can the client send any name?
- **Callers of `list_users`:** does anything besides the console rely on getting the full list? It now returns 25 users by default.

The fixes are small. If the console team needs the pager today, it could ship as its own PR once 3 and the `list_users` part of 5 are fixed. Bulk deactivation should wait for 2 and 4, plus answers on the first two questions.