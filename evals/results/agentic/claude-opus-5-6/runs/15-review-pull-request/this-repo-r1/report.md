I would not merge PR 482 as it is. I applied the patch to a scratch copy, where the 28 tests pass as the description says, but they cover none of the problems I found.

**These four block the merge:**
1. **SQL injection in search** (`adminhub/search.py:13`): the search term goes straight into the SQL. Searching `O'Brien` crashes, and a crafted term let me read the database schema.
2. **Audit failures are hidden** (`adminhub/audit.py:15`): if the audit entry can't be written, the user is still deactivated and the response is 200.
3. **Single deactivations aren't audited** (`adminhub/users.py:47`): the description says compliance wants every deactivation logged, but only the bulk path does it.
4. **The page count is rounded down** (`adminhub/api.py:37`): 26 users at 25 per page gives 1 page, so the pager never shows the last user.

**I'd fix these in the same PR:**
- Bulk deactivation writes audit entries for users that don't exist or were already inactive.
- Bad parameters raise exceptions instead of returning a 400, and `per_page=-1` returns every user.
- Search ignores `per_page` and returns no page information.
- Users with the same name have no fixed order in search, so one can repeat or go missing between pages.
- The README still says `list_users` returns everyone, but it now returns only the first 25 by default.

**One question for you or Dana:** where does `actor` come from? It is read from the request parameters. If the web layer passes on what the client sends, anyone can put someone else's name in the audit log. The web layer isn't in this repo, so I couldn't check.

If the console team needs the pager today, the paged list could ship on its own once its page count, parameter checks and README entry are fixed.

The full review is in `REVIEW.md`, with a suggested fix for each finding and tests for most. I haven't changed any code or committed anything.