The email, name and role rules now live in `src/userValidation.js`, and `createUser`, `updateUser` and `inviteUser` all use it. A rule or message fix now only has to be made once.

Each handler still states what's different about it:

| Handler | What it passes to the shared check |
| --- | --- |
| `createUser` | all three fields, with the role defaulting to `member` |
| `updateUser` | only the fields present in the request |
| `inviteUser` | all three fields, a blank name allowed, and no `owner` role |

**One behavior change:** `inviteUser` now lowercases emails. Before, it kept the capitals, so inviting `ANN@Example.com` succeeded even though `ann@example.com` was already a user. `docs/api.md` says invitation emails are stored in lowercase and matched case-insensitively, so this was a bug that only one of the three copies had. Your store is in memory, but if invitations are saved anywhere else, existing mixed-case ones would need lowercasing.

**Checks**
- I added 9 tests. On the old code, only the lowercase-email one failed; `npm test` now passes 25 of 25.
- I also ran the old and new handlers side by side on 5,835 request bodies each. `createUser` and `updateUser` returned identical results. `inviteUser` differed in 102 cases, all with capitals in the email.

**Left as it was, but you might want to change it**
- `inviteUser` accepts a non-string name such as `5` and stores it as an empty string. The docs only say the name may be missing or empty.
- `createUser` doesn't check pending invitations, so you can create a user for an email that has one. That may be intended, for example when the invitee accepts.

I also added the new file to the layout list in `README.md`. Nothing is committed.