The email, name and role checks for all three handlers now live in `src/userValidation.js`, so a fix to them only has to be made once. `npm test` passes, 34 of 34.

**One behavior change:** `inviteUser` didn't lowercase emails, although `docs/api.md` says invitation emails are stored in lowercase. Because of that, inviting `ANN@example.com` when `ann@example.com` already existed created an invitation instead of returning 409. Sharing the email rule fixes this, and I added two tests in `test/inviteUser.test.js` that failed before the change and pass now.

**Differences I kept**, since the docs call for them:
- **Create:** the role defaults to `member`.
- **Update:** only the fields you send are checked.
- **Invite:** the name is optional, the role is required, and `owner` can't be granted.

I also added `test/validation.test.js`, which checks the messages, their order and the edge cases through the three handlers. It passed against the old code before I changed anything. I added the new file to the layout list in the README too.

**One thing you might want to change:** `inviteUser` accepts a non-string name such as `42` and stores it as `""`. The docs only say the name may be missing or empty, so rejecting it may be better. I left it as it was; if you want it changed, it's now a fix in `checkOptionalName`, along with a message for that case.

Nothing is committed yet.