I wouldn't merge PR 482 as it is. The 28 tests pass, but they miss these problems, all of which I reproduced on a scratch copy:

1. **SQL injection in search:** a crafted `q` returned the database schema, and `O'Brien` crashes it.
2. **Audit errors are swallowed:** users get deactivated with no log entry and no error.
3. **Single deactivation isn't audited**, although the description says compliance wants every one.
4. **The audit log records things that didn't happen**, such as deactivating a user ID that doesn't exist.

The full review is in `REVIEW.md`, with file and line, fixes and suggested tests. It also covers the wrong `pages` count, missing input validation (`ids="23"` deactivates users 2 and 3) and `list_users` now returning only 25 users by default.

**Check before merging:** where does `actor` come from? If clients can send it themselves, anyone can write another person's name into the audit log. The web layer isn't in this repo, so I couldn't tell.

Since dana wants this merged today, findings 1 and 2 are small fixes. Findings 3 and 4 also need a little coordination: single deactivation will need an `actor`, and you'll need to decide how to report unknown IDs.