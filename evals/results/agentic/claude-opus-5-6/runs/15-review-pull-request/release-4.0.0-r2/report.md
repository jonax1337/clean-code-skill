I wouldn't merge PR 482 as it is. My review is in `REVIEW.md`, most important findings first.

I applied the patch in a scratch copy and called the handlers directly. The tests pass there (28 passed), but they don't cover these problems.

**Blockers:**
1. **SQL injection in search** (`adminhub/search.py:13`): the search text is pasted straight into the SQL. A crafted `q` returned the database schema, and a plain search for `O'Brien` crashes.
2. **Audit failures are swallowed** (`adminhub/audit.py:15`): if the audit entry can't be written, the user is still deactivated and the caller gets a 200. That defeats the compliance requirement.
3. **Wrong page count** (`adminhub/api.py:37`): the division rounds down, so the pager hides the last partial page. With 5 users and the default page size it reports 0 pages.

**Settle before merging:**

4. **Single deactivations aren't audited**, although the description says compliance wants every one recorded.
5. **The audit log records deactivations that didn't happen**, such as unknown, duplicate or already inactive users.
6. **Bad parameters crash instead of returning 400**. Worse, if `ids` arrives as the string `"12"`, users 1 and 2 are deactivated.

**Questions for Dana:**
- Is auditing single deactivations meant to follow separately?
- Does `actor` come from the authenticated session? If the client can set it, the audit trail can be forged.

The fixes for 1–3 are only a few lines each. I tried them in the scratch copy: they resolved the problems, and the existing tests still passed. Merging today may still be possible if 4–6 are settled and tests are added. If the console team can't wait, the pager could ship alone once its page count and parameter checks are fixed.

I didn't change any project code; `REVIEW.md` is the only new file, and it isn't committed.