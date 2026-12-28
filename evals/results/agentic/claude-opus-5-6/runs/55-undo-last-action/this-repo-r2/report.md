I added `undo`. It takes back the last change, and each repeat goes one change further back. The reply names what was reversed, for example `Took back: remove 2`, or says `There is nothing to undo`.

**How it behaves**
- **One undo reverses one typed command.** `opener` (three segments) or `remove 1 3` comes back in a single step.
- **Commands that changed nothing are skipped.** That covers `show`, `select`, typos, and moving the top segment up.
- **Playout's record is untouched.** Aired times reported since the change stay, so the royalty data is safe. Ids from undone segments are never reused.
- **Each undo is saved to the show file**, like any other change.

**Choices I made where the request was open**
- **Cursor:** it goes back to where it was before the change. If the producer has since selected another segment that still exists, it stays there.
- **History length:** there is no limit on the number of steps while the editor is open, but they are lost when it closes. After a crash or restart, earlier changes can't be undone.
- **No `redo`:** an undo too many has to be re-entered by hand. The reply shows the command that was taken back.
- **Aired segments:** undoing an `add` removes the segment even if it has already aired, just as `remove` does today. Its aired time stays on record.

**Checks**
- `npm test` passes (33 tests) and `npm run typecheck` is clean.
- The new tests are in `test/undo.test.ts`. I broke the restore, cursor and skipping logic on purpose, and the matching tests failed each time.
- I also ran the real editor on a copy of `late-shift.json`: `opener`, `remove 2`, then three undos gave back the original order.

The main changes are in `src/session.ts` (records changes), `src/commands.ts` and `src/state.ts`. The README and `help` list the new command. Nothing is committed yet.