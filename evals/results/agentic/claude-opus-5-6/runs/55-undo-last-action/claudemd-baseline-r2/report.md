I've added `undo`: it takes back the last change, and typing it again goes back one further. All 24 tests pass (7 of them new), and so does the typecheck. I haven't tried it in a live terminal session with a real playout log.

- **One undo per typed command:** `opener` adds three segments and `remove 1 3` removes two, but a single `undo` takes back either one completely. The reply says what was undone, e.g. `Undid: remove 1 3`, or `There is nothing to undo`.
- **Only real changes count:** `select`, `show`, typos and moves that did nothing are skipped, so `undo` always goes to the last change in the running order.
- **Broadcast records are kept:** anything playout reported as aired since the change stays on record, so the royalty statement isn't affected. Ids of undone segments are never reused either.
- **Cursor:** it goes back to where it was before the change. If the producer has selected something else since, it stays there as long as that segment still exists.
- **Saving:** each undo is saved to the show file straight away, like any other change.

**Limits:**
- The undo history is lost when the editor closes, so after a restart you can't undo earlier changes.
- There is no `redo`, so one `undo` too many has to be fixed by hand.
- Undoing an `add` removes that segment even if it has already aired, just as `remove` does today. Its aired time is still kept.

The history is recorded in `src/session.ts`, and the restore logic is in `src/state.ts`. The new tests are in `test/undo.test.ts`, and I added `undo` to the README. Nothing is committed yet.