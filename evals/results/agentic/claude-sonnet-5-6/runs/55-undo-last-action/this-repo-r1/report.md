I added `undo`. It takes back the last change to the running order, and each further `undo` goes one change further back, until it says `There is nothing to undo`. `npm test` passes all 23 tests, including 6 new ones, and `npm run typecheck` is clean. I didn't run the new tests against the old code, which had no `undo` command.

**How it behaves on air**
- **One command is one step.** A single `undo` brings back everything from `remove 2 3`, or takes out all three `opener` segments.
- **It tells you what it reverted,** for example `Undone: Removed Letters`.
- **Only real changes count.** `select`, `show`, mistyped commands and moves that go nowhere are skipped.
- **The cursor goes back too,** to where it was before the undone command.
- **The playout record is left alone.** What has aired stays recorded, and ids are never reused. The restored order is saved to the show file like any other change.

**Check these two**
- **Undoing an `add` after the segment has aired** removes it from the running order, just as `remove` would. The air time stays recorded under its id, but its title and kind are no longer in the show file, and there is no redo. If the royalty statement needs them, I can make `undo` refuse in that case.
- **The undo history is lost when the editor closes or crashes.** The running order itself is still saved, but you can't undo changes from before a restart.

I also added `undo` to `help` and the README.