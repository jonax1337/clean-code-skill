The email, name and role checks now live only in `src/userValidation.js`. `createUser`, `updateUser` and `inviteUser` all call it, so a fix there reaches all three. All 44 tests pass.

**One behaviour change:** `inviteUser` had drifted from the other two and didn't lowercase emails. `Bob@Example.com` was stored as typed, and inviting `ANN@example.com` got past the 409 check even when `ann@example.com` already existed. It now lowercases like the others, which is what `docs/api.md` already promised.

**Differences I kept, because the docs call for them:**
- **Create:** the role defaults to `member`, but an explicit `null` is still rejected.
- **Update:** only the fields that are present get checked.
- **Invite:** the name is optional, the role is required, and `owner` is rejected. These use separate checks (`checkOptionalName`, `checkInvitationRole`) in the same file, built on the same name limit and role list.

**Tests:** I added 28 tests through the handlers, covering messages and their order, the 80/81 character limit, null and non-string input, and that rejected requests save nothing. Against the old code, 25 of them passed, and the only 3 failures were the invitation lowercase cases. I also added the new file to the README layout list.

**Noticed but left alone:** `deleteUser` refuses to remove the last owner, but `updateUser` lets you change that same owner to another role, leaving no owner at all. The docs don't mention this case. Do you want `updateUser` to block it too?

Nothing is committed yet.