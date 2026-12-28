I added `undo`: it takes back the producer's last change, and typing it again goes one change further back each time. All 30 tests pass (13 of them new) and the type check is clean. I also tried it in the real editor on a copy of the Late Shift show.

- **One command is one step:** `opener` or `remove 1 3` comes back whole with a single `undo`.
- **The reply says what was undone:** for example `Took back: remove 3`, or `There is nothing to undo`.
- **Only real changes count:** `select`, `show`, typos and moves that went nowhere are skipped, so `undo` always goes to the last actual edit.
- **The cursor goes back too:** it returns to where it was before the undone change, so the next `add` lands in the right place. If the producer used `select` after that change, that selection is replaced.
- **Playout reports are never undone:** anything that aired in the meantime stays on record for the royalty statement.
- **Ids are not reused:** after undoing an `add`, the next new segment gets a fresh id, so playout can't confuse the two.
- **The show file is saved after an undo,** as after any other change.

The history is in the new `src/history.ts`, with tests in `test/undo.test.ts`. `undo` is also in `help` and the README.

**Limits:**
- There is no `redo`, so one `undo` too many has to be re-entered by hand. That could matter during a live show, and it would be a sensible next step if you want it.
- The history lasts only while the editor is open. After a restart or crash the show is intact, but earlier changes can't be undone.

I haven't committed anything.