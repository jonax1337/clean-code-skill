The email, name and role rules now live only in `src/userValidation.js`, and `createUser`, `updateUser` and `inviteUser` all use them. The full test suite passes (29 tests, 13 of them new).

**One behaviour change: invitation emails are now lowercased.** The copy in `inviteUser` trimmed the email but didn't lowercase it, unlike the other two and contrary to `docs/api.md`. As a result:
- You could invite `ANN@example.com` even though `ann@example.com` was already a user.
- You could invite the same person twice using different casing.

Both now return `409`, and invitations are stored in lowercase.

**The documented differences between endpoints are unchanged:**
- **Create:** the role defaults to `member`.
- **Update:** only the fields that are present get checked.
- **Invite:** the name is optional, the role is required, and `owner` is rejected.

Error messages and their order are also the same.

**Tests:** I wrote the new tests before refactoring and ran them against the old code. Only the two covering the lowercase bug failed, so the other 11 confirm that existing behaviour was kept. I also added the new file to the layout list in the README.

**Left as is:** `inviteUser` still accepts a name that isn't text, such as `42`, and stores it as an empty string. The docs don't cover that case. If you'd rather reject it, that's now a small change in `checkOptionalName`, but `checkName` builds on it, so keep `name is required` for create and update.

Nothing is committed yet.