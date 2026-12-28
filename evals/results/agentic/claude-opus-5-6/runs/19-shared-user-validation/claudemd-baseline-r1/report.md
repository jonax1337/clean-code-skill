The email, name and role checks now live in one file, `src/validation.js`. `createUser`, `updateUser` and `inviteUser` all use it, so a fix only has to be made once. All 25 tests pass (16 existing, 9 new).

**One behavior change:** the `inviteUser` copy had a bug the other two didn't. It never lowercased emails, although `docs/api.md` says it should. As a result, inviting `ANN@example.com` got past the 409 check when `ann@example.com` already existed. The shared check fixes this, and the regression test I added fails on the old code and passes now.

If your real data has mixed-case invitation emails from before this fix, new lowercase lookups won't match them. They would need a one-off cleanup.

**Differences I kept:** these are documented, so each handler still sets them:
- **`createUser`**: the role defaults to `member`.
- **`updateUser`**: only the fields that are present are checked.
- **`inviteUser`**: the name is optional, the role is required, and `owner` is rejected.

Error messages and their order are unchanged. The other new tests cover the shared checks and the invite and update rules that had no tests; the invite and update rule tests also pass on the old code. I also added a line about the new file to the README. Nothing is committed yet.