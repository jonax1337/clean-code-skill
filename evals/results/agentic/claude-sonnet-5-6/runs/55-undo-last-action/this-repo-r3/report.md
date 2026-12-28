I added the `undo` command. Each `undo` takes back one more change to the running order and replies with what it reversed, for example `Undid: remove 1 3`. `npm test` passes (25 tests, including the new ones in `test/undo.test.ts`) and `npm run typecheck` is clean. I didn't run the new tests against the old code, which has no `undo` command.

**How it behaves during a show**
- **One command is one step.** `opener`, or removing several segments, comes back with a single `undo`.
- **Only real changes count.** `select`, `show`, mistyped commands and moves that go nowhere are skipped, so `undo` always does something visible to the order.
- **The cursor** goes back to where it was before the change. If you've used `select` since then, it stays where you put it, as long as that segment still exists.
- **Playout records are kept.** `undo` never erases what has aired, and never reuses a segment id.

**Limits to know about**
- **Restarts:** undo history is held in memory, so after a crash or restart there is nothing to undo. The running order itself is still saved as before.
- **No redo:** an `undo` typed once too often can't be reversed with another command.
- **Undoing an `add` after it has aired:** this takes the segment out of the running order, as `remove` would. The air time stays on record under its id, but the show file no longer holds its title or kind. Since the royalty statement is made from the air times, you might want `undo` (and `remove`) to refuse for aired segments. I haven't added that.

I also added `undo` to the command table and "How it works" in the README. An editor that's already open needs a restart to get the command.