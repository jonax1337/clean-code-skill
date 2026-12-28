I added the `undo` command. Each time you type it, it takes back one more change, and it replies with what it reversed, for example `Undid: remove 1 3`. The tests pass (20 of 20, including 3 new ones) and so does the typecheck.

- **One line typed is one step.** A single `undo` brings back everything from `remove 1 3`, or takes out all three segments added by `opener`.
- **Only real changes count.** `select`, `show`, mistyped commands and moves that go nowhere are skipped, so `undo` never appears to do nothing.
- **The cursor comes back too.** It returns to where it was just before the change you're undoing.
- **The playout record is left alone.** Undo never erases what has aired, and never reuses a segment id, since playout knows segments only by id.
- **The restored order is saved** to the show file straight away, like any other change.

Two limits to tell producers about:

- **Closing the editor clears the history.** After a crash or restart the show file is intact, but there is nothing to undo.
- **Undoing an `add` removes that segment even if it has since aired**, just as `remove` would. Its air time stays on record, but its title is no longer in the running order. If the royalty statement needs that title, I'd suggest having `undo` refuse in that case.

There is no `redo`, so an `undo` typed once too often has to be redone by hand. I can add one if that's likely to happen on air.