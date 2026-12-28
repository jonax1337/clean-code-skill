The email, name and role checks now live in one place, `validateUser` in `src/validation.js`, and `createUser`, `updateUser` and `inviteUser` all call it. A fix to a rule now only has to be made there. `npm test` passes, 23 of 23.

**One behavior change:** `inviteUser` was trimming emails but not lowercasing them, unlike the other two handlers and `docs/api.md`. It now lowercases them, so:
- Invitations are stored in lowercase.
- Inviting `ANN@example.com` when `ann@example.com` already exists now returns `409` instead of creating an invitation.

The differences that `docs/api.md` describes are kept, as options on the shared function:

| Handler | What's different |
| --- | --- |
| `createUser` | role defaults to `member` |
| `updateUser` | only the fields present are checked |
| `inviteUser` | name is optional, role is required, `owner` isn't allowed |

Error messages and their order are unchanged. The "email already in use" checks stay in each handler, since they look up different things.

I added tests for the shared function, the lowercase fix and the rule against inviting an `owner`, and a line in the README's layout section. Nothing is committed.