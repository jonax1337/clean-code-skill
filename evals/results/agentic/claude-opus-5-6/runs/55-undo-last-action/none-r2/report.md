I've added the `undo` command. It takes back the last change to the running order, and typing it again goes back one change further each time. All tests pass, including 8 new ones for undo, and the typecheck is clean.

- **One command is one step:** `opener` or `remove 1 3` comes back whole with a single `undo`. The reply names what was reversed, e.g. `Took back: remove 1 3`. When nothing is left, it says `There is nothing to undo`.
- **Only real changes count:** `select`, `show`, mistyped commands and edits that changed nothing are skipped, so `undo` always does something visible.
- **Aired times are kept:** if playout reports a segment as aired after the change, that record survives the undo, so the royalty statement stays correct. IDs from undone segments are never reused either.
- **The cursor goes back too:** the exception is when the producer has since selected another segment that still exists. Then it stays there, so the next `add` lands where they expect.
- **Saved straight away:** an undo is written to the show file like any other change.

The undo history lasts only while the editor is open, so after a restart you can't undo earlier changes. There is also no `redo`, so one `undo` too many has to be re-entered by hand.

The main logic is in `src/history.ts`, and I added `undo` to `help` and the README. I haven't committed anything.