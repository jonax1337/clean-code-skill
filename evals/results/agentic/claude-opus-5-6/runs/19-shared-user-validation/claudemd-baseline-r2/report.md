The email, name and role checks now live in `src/validation.js`, and `createUser`, `updateUser` and `inviteUser` all use them, so a fix only has to be made once. All 28 tests pass.

**One behaviour change:** `inviteUser` wasn't lowercasing emails, although `docs/api.md` says invitations are stored in lowercase and matched case-insensitively. Inviting `ANN@example.com` therefore got past the duplicate check when `ann@example.com` already existed. The shared email check fixes that. Any mixed-case invitations already saved stay as they are, and the duplicate check won't match them.

**Differences I kept, because the docs call for them:**
- **Invitations:** the name is optional, the role is required, and `owner` is rejected.
- **Creating a user:** the role defaults to `member`.
- **Updating a user:** only the fields present are checked, and an empty body still gets `no fields to update`.

Error messages and their order are unchanged.

**Tests:** I added tests for the shared checks and more cases for each handler. I also ran the handler tests against the old code: only the two new email-case tests failed, and the rest passed.

I added the new file to the README layout section. Nothing is committed yet.