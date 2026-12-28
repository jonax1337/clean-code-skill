The email, name and role checks now live in `src/userValidation.js`, and `createUser`, `updateUser` and `inviteUser` all use it. A fix to a rule or message now only has to be made there. `npm test` passes, 34 of 34.

**One behavior change:** `inviteUser` wasn't lowercasing emails, though `docs/api.md` says invitation emails are stored in lowercase. Using the shared email check fixes that:
- `Bob@Example.com` is now stored as `bob@example.com`.
- Inviting `ANN@example.com` when `ann@example.com` already exists now returns `409`. Before, it created an invitation.
- A second invitation that differs only in case is now rejected too.

**Differences between the endpoints that I kept**, because the docs call for them:
- **Name:** it is optional for invitations and required for new users, and for updates that include it.
- **Role:** it defaults to `member` on create, is required on invite, and `owner` can't be granted by invitation.
- **Partial updates:** `updateUser` still validates only the fields you send.

**Tests:** I added `test/userValidation.test.js`, which checks the rules through all three handlers. Apart from the two lowercase tests, it passed against the old code before I changed anything. I also added the new module to the layout list in `README.md`.

`inviteUser` still accepts a non-string name such as `42` and stores it as an empty string. The docs only say the name may be missing or empty, so you may want to reject other types; I left that as it was. Nothing is committed.