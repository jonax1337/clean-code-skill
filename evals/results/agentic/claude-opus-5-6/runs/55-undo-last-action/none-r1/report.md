I've added an `undo` command. It takes back the last change, and typing it again goes one change further back. It replies with what it took back, e.g. `Undid: remove 1 3`, or `There is nothing to undo`. All tests pass, including 8 new ones, and so does the typecheck.

- **One command is one step:** a single `undo` reverses the whole `opener`, or a `remove` with several ids.
- **Only real changes count:** `undo` skips `select`, `show`, typos and moves that had no effect, so it always takes back something visible.
- **The broadcast record is safe:** aired times that came in after the change are kept, so the royalty statement isn't affected. Ids are never reused either, so playout can't mix up segments.
- **Cursor:** it goes back to where it was before the change. If the producer has since selected another segment that's still there, it stays on that one.
- **Saving:** each undo is saved to the show file straight away, like any other change.

**Limits:**
- The undo history is lost when the editor closes, so after a crash or restart you can't undo earlier changes.
- There is no `redo`, so one `undo` too many has to be fixed by hand.

The core of it is in `src/history.ts`, and I've updated the README and `help`. Nothing is committed yet.