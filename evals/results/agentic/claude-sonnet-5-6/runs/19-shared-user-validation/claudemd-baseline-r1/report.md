The email, name and role checks now live in one place, `validateUser` in `src/validation.js`, and `createUser`, `updateUser` and `inviteUser` all call it. `npm test` passes all 25 tests, including the new ones for the shared validator and for invitations.

The differences between the three endpoints are now explicit options:

| Handler | Options |
| --- | --- |
| `createUser` | `defaultRole: 'member'` |
| `updateUser` | `partial: true`, so only the fields sent are checked |
| `inviteUser` | `nameOptional: true`, and `roles` excludes `owner` |

**One behavior change:** `inviteUser` now lowercases emails, as `docs/api.md` already said it should. Before, it kept the original case, so you could invite `ANN@example.com` while `ann@example.com` was already a user; that now returns `409`. If invitations are persisted anywhere outside this in-memory store, any mixed-case ones would need lowercasing, or the duplicate check will miss them.

The error messages and their order are unchanged. Duplicate-email checks stay in each handler because they differ by endpoint. I also added a line for the new file to the layout section of the README. Nothing is committed.