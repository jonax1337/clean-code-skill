I've added `undo`: it takes back the last change to the running order, and each repeat goes one change further back. The reply says what was undone, e.g. `Took back: remove 1 2`, or `There is nothing to undo` once no changes are left.

**How it behaves**
- **Whole commands:** one `undo` reverses everything a command did, so all three `opener` segments or every segment in `remove 1 3`.
- **Skipped commands:** `show`, `select`, mistyped commands and edits that changed nothing don't use up an undo.
- **Broadcast record:** the aired times from playout are never undone, because the royalty statement depends on them. Segment ids are never reused either, so an added segment that you undo leaves a gap in the numbering.
- **Cursor:** it goes back to where it was before the change. If the producer has since selected another segment that is still there, it stays on that one.
- **Saving:** the show file is saved after each undo, like any other change.

**Checks:** `npm test` passes (33 tests, up from 17), and so does `npm run typecheck`. I also ran the real editor on a copy of `late-shift.json`: after `opener` and `remove 1 2`, two undos restored the original order.

The history logic is in `src/history.ts`, its tests are in `test/undo.test.ts`, and I updated the README. Nothing is committed yet.

**Limits**
- The history isn't saved, so after closing or crashing the editor you can't undo earlier changes.
- There is no `redo`. If someone undoes one step too many, they have to make that change again by hand; `redo` would be a sensible next step if that happens on air.