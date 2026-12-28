I added the `undo` command. Each `undo` takes back one earlier change, until it says there is nothing left to undo. All 22 tests pass, including 5 new ones, and the typecheck is clean.

**What a producer will see**
- **One command is one step.** A `remove 1 3` or `opener` is taken back in a single `undo`.
- **The reply says what was taken back**, for example `Undone: Removed Hello, Letters`, so they can check it on air.
- **Only changes to the running order count.** `select`, mistyped commands and commands that change nothing are skipped. The cursor goes back to where it was before the undone change.

**What undo leaves alone**
- **Aired times:** they record what was actually broadcast, and the royalty statement is made from them.
- **Segment ids:** if you undo an `add`, the next new segment gets a fresh id, because playout knows segments only by id.

**Limits to know about**
- **Restarting loses the history.** The undone running order is saved to the show file as usual, but after a crash or restart there is nothing to undo.
- **Aired segments:** undoing an `add` removes that segment even if it has since aired, just as `remove` would. Its aired time is kept, but its title is no longer in the running order. If the royalty statement needs the title, `undo` and `remove` should probably both refuse or warn for aired segments.
- **No redo:** an `undo` typed once too often can't be reversed with a command.

The main change is in `src/session.ts` and `src/commands.ts`, with a new restore action in `src/state.ts`. I also updated the README. Nothing is committed.