The email, name and role checks now live only in `src/userValidation.js`, so a validation fix has to be made once. `npm test` passes: 33 tests, 17 of them new.

**Structure:** the module exports `validateNewUser`, `validateUserChanges` and `validateInvitation`, one for each handler. They share the same field checks, and the handlers keep only the 404/409 logic and the store call.

**One behaviour change:** `inviteUser` was missing the lowercase step the other two had, so `ANN@example.com` could be invited even though `ann@example.com` already existed. `docs/api.md` says invitation emails are stored in lowercase and matched case-insensitively, so invitations now follow that rule. If your real store holds invitations saved with mixed-case emails, they won't match the lowercase lookup until they are converted.

**Differences I kept, because the docs call for them:**
- **Invitations:** the name can be empty, the role is required, and `owner` is rejected.
- **Creating a user:** the role defaults to `member`.
- **Updating a user:** only the fields that are present are checked, and a body with none of them returns `no fields to update`.

**Tests:** I wrote the new tests before refactoring and ran them against the old code. Only the three covering the invitation email bug failed. The rest passed before and after, including checks on message wording and order, the 80/81-character name limit and the allowed roles.

**Left alone:** the paging checks in `listUsers` aren't user validation. I also added a line about the new file to the README's layout section. Nothing is committed yet.