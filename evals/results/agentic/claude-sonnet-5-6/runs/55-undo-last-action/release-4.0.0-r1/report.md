I added the `undo` command. Each `undo` takes back one more change, latest first, and replies with what it reversed, for example `Undid: remove 1 3`, so the producer can see what just happened. `npm test` passes (23 tests) and `npm run typecheck` reports no errors.

How it behaves during a show:
- **One typed command is one step.** `opener`, or `remove` with several ids, comes back with a single `undo`.
- **Only changes to the running order count.** `show`, `help`, `select`, mistyped commands and moves that go nowhere are skipped. The cursor goes back to where it was before the undone change.
- **Playout's records are never undone.** Aired times stay, and ids are still never reused.
- **The show file is saved after an undo**, like after any other change.

Two limits to know about:
- **Restarting the editor clears the undo history.** The running order itself is still saved. If producers need to undo across a crash, the history would have to be saved to disk too.
- **Undoing an `add` removes the segment even if it has already aired.** Its aired time is kept, but its title and length leave the show file, which could matter for the royalty statement. `remove` already does this today. If aired segments should be protected, I'd handle it for both commands.

There is no redo, so an `undo` typed once too often can't be reversed with a command. That would be the next thing I'd add if producers want it.