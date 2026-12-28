The email, name and role checks now live only in `src/userValidation.js`, and `createUser`, `updateUser` and `inviteUser` all use them. A fix to any of those rules is now made once. All 40 tests pass (`npm test`); nothing is committed.

**One behaviour change: invitation emails are now lowercased**
- `inviteUser` had drifted from the other two: it trimmed the email but never lowercased it.
- So `ANN@example.com` could be invited even though `ann@example.com` was already a user or already had a pending invitation.
- `docs/api.md` says invitation emails are stored in lowercase, so I treated this as a bug, and the shared check fixes it.
- If you keep invitations in a real database, any existing mixed-case ones won't match the lowercase lookup.

**Differences I kept, because the docs describe them**
- **Create:** a missing role defaults to `member`.
- **Update:** only the fields present in the request are checked.
- **Invite:** the name may be empty, the role is required, and `owner` is rejected. These have their own functions, `validateOptionalName` and `validateInvitableRole`, next to the standard ones.

**Tests:** I added 24 tests through the handlers and ran them on the old code first. 21 passed there, so they pin the existing behaviour, including exact messages and their order. The other 3 failed, and they cover the lowercase bug. I also added the new file to the layout section of the README.

**Question for you:** should an invitation with a non-text name, such as `name: 42`, be rejected? Today it's accepted and stored as an empty name, and the docs don't cover that case. I left it alone; changing it would be a small edit in `validateOptionalName`, but it needs an agreed error message because clients match on the wording.