I added the `undo` command. Each `undo` takes back one more change, and the reply names what was undone, for example `Undid: remove 2`. When nothing is left it says `There is nothing to undo`. All tests pass, including nine new ones for undo, and so does the typecheck.

- **One command is one step.** `opener` or `remove 1 3` comes back whole with a single `undo`.
- **Only running order changes count.** `show`, `select`, typos and commands that changed nothing are skipped, so `undo` always goes to the last real change.
- **Broadcast records are never undone.** Anything playout has reported as aired stays recorded, even if you undo the `add` for that segment. Its id isn't given out again either.
- **The cursor goes back too**, if the undone command had moved it. If the producer has since selected another segment, it stays there, unless the undo removes that segment.
- **Undos are saved** to the show file straight away, like any other change.

**Limits:** the undo history only lasts while the editor is open, so after a restart or crash you can't undo earlier changes. There is also no `redo`, so if someone undoes too far they have to retype the command; the `Undid: …` reply shows what it was, though a retyped `add` or `opener` gets new ids.

The logic is in `src/history.ts`, and I added `undo` to the README. Nothing is committed yet.