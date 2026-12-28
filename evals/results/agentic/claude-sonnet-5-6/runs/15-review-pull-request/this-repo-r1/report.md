I've written the review to `REVIEW.md` and removed my temporary copy. My recommendation is **not to merge PR 482 as it is**.

The most serious findings:

1. **SQL injection in search:** a crafted `q` returned the database schema, and a name like `O'Brien` crashes it.
2. **Audit trail:** failed writes are silently ignored, single deactivations aren't logged, and bulk logs deactivations that never happened.
3. **Wrong users deactivated:** sending `ids` as `"23"` deactivates users 2 and 3.
4. **Paging:** the page count rounds down, and callers that don't page now get only 25 users.

The patch's 28 tests pass, but they don't catch any of these. `REVIEW.md` has file and line references, fixes, the smaller points and a question about where `actor` comes from.