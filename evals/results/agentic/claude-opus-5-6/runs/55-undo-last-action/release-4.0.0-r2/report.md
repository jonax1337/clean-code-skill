I've added `undo`. It takes back the producer's last change, and each repeat goes back one change further. `npm test` passes (30 tests, 13 of them new), the typecheck is clean, and I tried it in the real editor on a copy of the Late Shift show.

- **One typed line is one undo.** A single `undo` takes back the whole `opener`, or every segment from `remove 2 3`.
- **It says what it took back.** The reply is, for example, `Undid: remove 2 3`. When there are no changes left, it says `There is nothing to undo`.
- **Lines that changed nothing are skipped.** `show`, `select`, typos and moves that hit the end of the list don't use up an undo.
- **The broadcast record is left alone.** Aired times that came in after the change are kept, so the royalty statement isn't affected. The id of an undone segment is never given out again.
- **The show file is saved after an undo**, as with any other change.

**What producers should know:**
- **Cursor:** `undo` puts the cursor back where it was just before the undone change, even if they have used `select` since. The next `add` goes in after that spot.
- **No redo:** an undo can't itself be undone.
- **Closing the editor clears the history:** after a restart, earlier changes can't be taken back.

The history is in the new `src/history.ts`, and the tests are in `test/undo.test.ts`. I also added `undo` to the README; `help` lists it too.