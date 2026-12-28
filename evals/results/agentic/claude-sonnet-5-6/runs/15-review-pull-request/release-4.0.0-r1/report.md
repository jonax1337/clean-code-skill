I wrote the review to `REVIEW.md`. **I would not merge PR 482 as it is**, even though its tests pass (28 passed on a scratch copy with the patch applied).

The most serious problems:
1. **SQL injection in search.** A crafted `q` can read other tables, including the audit log, and a name like `O'Brien` crashes the query.
2. **Audit failures are swallowed.** When the audit write fails, users are still deactivated and the request returns 200.
3. **Single deactivation isn't audited**, although the description says every deactivation must be.
4. **Bulk deactivation gets things wrong.** It logs unknown and duplicate IDs, and `"ids": "23"` deactivates users 2 and 3.
5. **Paging is off.** The page count rounds down, and callers that send no `page` now get only 25 users.

The review also covers input validation, smaller points, the tests to add and what's worth keeping.

**Check before merging:** where does `actor` come from? If it's taken from the client's request, anyone can put any name in the audit log. The web layer isn't in this repo, so I couldn't tell.

If you need something out today, the pager is the closest to ready: fix the page count, its input validation and the effect on existing callers, and ship it on its own.