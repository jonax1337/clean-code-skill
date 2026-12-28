I added the `undo` command. Each `undo` takes back one more change, and the reply says which one (for example `Undid: remove 1 3`). All 20 tests pass, including 3 new ones, and the typecheck is clean.

- **One typed line is one step.** A single `undo` reverses all of `remove 1 3`, or the whole three-segment `opener`.
- **Only real changes count.** `show`, `select`, a mistyped command or a move past the end don't use up an undo. Undoing does put the cursor back where it was before that change.
- **Playout's record is left alone.** Aired times are never rolled back, and an undone segment's id isn't reused.

Two limits to tell producers about:

- **Restarting clears the history.** The show file is still saved after every change, including an undo, but after a crash or restart you can't undo anything from before it.
- **Undo can drop a segment that has already aired.** If someone adds a segment, it goes on air, and they then undo back past the `add`, it leaves the running order. Its aired time stays in the file, but its title and length don't. `remove` already behaves this way. Since the royalty statement is made from the aired record, you might want both to refuse or warn for aired segments; I can add that.

There's no `redo`, so an `undo` typed once too often means redoing that change by hand.