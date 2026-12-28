I added the `undo` command. It takes back the last change to the running order, and typing it again goes one change further back. `npm test` passes (24 of 24) and `npm run typecheck` reports no errors.

**What producers will see**
- One `undo` reverses one whole command, so `opener` or `remove 1 3` comes back in one go.
- The reply says what was taken back, for example `Undone: Removed Hello, Letters`. When there's nothing left, it says `Nothing to undo`.
- `select`, `show`, `help` and commands that changed nothing don't count, so no `undo` is wasted on them.
- The cursor goes back to where it was before the change, and the restored running order is saved to the show file.

**What undo leaves alone**
- The playout record of what aired stays as it is, because the royalty statement is made from it.
- Segment ids are never reused, so re-adding after an undo gets a new number.

**A decision for you:** if a segment was added and has **since aired**, undoing the addition keeps it in the running order and says so: `Kept Station jingle: it has aired`. This stops repeated undos from silently dropping something that was broadcast. A producer can still `remove` it deliberately. If you'd rather undo removed it too, that's a small change.

**Limit:** the undo history is held only in memory. After a crash or restart, the running order is still saved, but you can't undo changes made before the restart. There's also no redo, so an `undo` typed once too often has to be fixed by hand.

The main change is in `src/commands.ts` and `src/state.ts`, the new tests are in `test/undo.test.ts`, and I added `undo` to the README. Nothing is committed.