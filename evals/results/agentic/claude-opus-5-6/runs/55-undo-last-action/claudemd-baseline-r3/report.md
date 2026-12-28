I've added `undo`: it takes back the last change to the running order, and each repeat goes one change further back. All tests pass, including 9 new ones, and so does the typecheck. I also ran `opener` followed by `undo` in the real editor on a copy of the sample show, and the running order came back as it was.

- **One command is one step.** A mistaken `opener` or `remove 1 3` comes back whole with a single `undo`.
- **It says what it did.** The reply is, for example, `Took back: remove 3`, or `There is nothing to undo`.
- **Only real changes count.** `select`, `show`, typos and moves that had no effect are skipped, so `undo` always goes to the last actual edit.
- **The broadcast record is safe.** Aired times that playout reported after the change are kept, and the ids of undone segments are never reused.
- **The cursor goes back too.** If the producer has since selected another segment that is still there, the cursor stays on it.
- **It is saved like any other change.** The show file is updated after each `undo`.

**Limits:** the undo history is lost when the editor is closed, so changes from before a crash or restart can't be taken back. There is also no `redo`, so one `undo` too many has to be redone by hand.

The main change is in `src/commands.ts` and `src/session.ts`, with the new tests in `test/undo.test.ts`. I also added `undo` to the README, and it shows up in `help`. Nothing is committed yet.