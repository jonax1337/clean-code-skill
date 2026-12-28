Producers can now type `undo` to take back their last change, and type it again to go one change further back. The reply names what was undone, e.g. `Undid: remove 2 3`, and at the end of the history it says `There is nothing to undo`.

**How it behaves**
- **One command is one step.** `opener` or `remove 1 3` comes back whole with a single `undo`.
- **Only real changes count.** `show`, `select`, typos and edits that changed nothing (like moving the top segment up) are skipped.
- **Playout reports are kept.** Aired times stay recorded even if they came in after the change being undone, so the royalty record isn't affected. Ids are still never reused.
- **The cursor goes back too**, unless the producer has moved it since the change. In that case it stays put, so the next `add` lands where they expect.
- **The show file is saved** after an undo, like after any other change.

The logic is in `src/state.ts`, `src/session.ts` and `src/commands.ts`. `help` and the README cover the new command.

**Testing:** all 28 tests pass (11 of them new), and so does the type check. I also broke the key rules one at a time (kept airtimes and ids, cursor handling, undo not recording itself), and the new tests failed each time. A run of the real editor on a copy of `late-shift.json` worked as well.

**Limits to know about**
- The history lasts only while the editor is open. After a restart or crash the show file is intact, but earlier changes can't be undone.
- There is no `redo`, so one `undo` too many has to be re-entered by hand. If you expect that during a live show, it would be a sensible next addition.
- Undoing an `add` removes the segment even if it has already aired, just as `remove` does today. Its aired time stays on record.