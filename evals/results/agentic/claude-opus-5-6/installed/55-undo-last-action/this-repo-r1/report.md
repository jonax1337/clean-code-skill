I added an `undo` command: it takes back the last change to the running order, and each further `undo` goes back one more. All tests pass, including 8 new ones, and so does the type check. I also ran it in the real editor on a copy of `late-shift.json`.

**How it behaves on air**
- **Whole commands:** one `undo` reverses one typed line. `remove 2 3` brings both segments back, and `opener` takes out all three of its segments.
- **Reply:** it names what was reversed, e.g. `Undid "remove 2 3"`. When nothing is left, it says `There is nothing to undo`.
- **Skipped commands:** `show`, `select`, typos and moves that had no effect don't use up an undo.
- **Broadcast record:** aired times are never rolled back, even if playout reported them after the change being undone, so the royalty statement stays right.
- **Segment ids:** ids of undone segments aren't reused, because playout may already know them.
- **Saving:** the show file is saved after each undo, like any other change.

**Choices I made**
- **Cursor:** it goes back to where it was before the change, so the next `add` lands in the right place. If the producer has since selected another segment that still exists, it stays there.
- **Restart:** the undo history is only kept in memory, so changes made before a restart or crash can't be undone.
- **No redo:** one `undo` too many has to be re-entered by hand. The reply shows the exact line to retype, though an `add` or `opener` gets new ids. A `redo` command would be a natural next step if producers overshoot.

The history is recorded in `src/session.ts`, and the command itself is in `src/commands.ts`. I also updated the README and `help`. Nothing is committed yet.