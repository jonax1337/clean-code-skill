The email, name and role rules now live in `src/userValidation.js`, and `createUser`, `updateUser` and `inviteUser` all use it. A fix to a rule or its message now only has to be made there. All 30 tests pass.

**One behavior change: invitations now lowercase the email.** `inviteUser` only trimmed it, although `docs/api.md` says emails are stored lowercase and matched case-insensitively. So `ANN@example.com` could be invited while `ann@example.com` was already a user. It now gets a `409`, and new invitations are stored in lowercase. The three tests for this failed on the old code. If your real store already holds mixed-case invitations, they won't match the lowercased lookup, so normalize them once.

**The differences between endpoints are unchanged:**
- **Create:** the role defaults to `member`.
- **Update:** only the fields you send are checked.
- **Invite:** the name is optional, the role is required, and `owner` can't be granted.

Error messages and their order are the same. Apart from the lowercase tests, the new tests also passed on the old code. I also added the new file to the layout list in the README.

**Noticed but left alone:** `updateUser` lets you change the only owner's role, leaving no owner, while `deleteUser` refuses to delete that person. The docs only mention the rule for deletion. If there should always be an owner, I can add the same check to updates.