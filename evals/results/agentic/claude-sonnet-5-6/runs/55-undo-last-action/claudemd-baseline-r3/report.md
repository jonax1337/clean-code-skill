I added the `undo` command. Each `undo` takes back one more change, and the reply names it (for example, `Undone: remove 1 3`) so the producer can see what just came back. `npm test` passes all 23 tests, including 6 new ones in `test/undo.test.ts`, and `npm run typecheck` reports no errors. I haven't tried it by hand in a live `npm start` session.

How it behaves:
- **One command is one step:** a single `undo` reverses a whole `opener` or a multi-segment `remove`.
- **Skipped:** `select`, mistyped commands and commands that changed nothing don't count as steps.
- **Cursor:** it goes back to where it was before the command being undone.
- **Playout record:** `undo` never erases what has aired, and never reuses a segment id.
- **Saving:** the restored running order is written to the show file like any other change.

I also added `undo` to `help` and the README.

Two limits to tell producers about:
- **Restarts:** the undo history is lost if the editor closes or the laptop crashes. The running order itself is still saved.
- **Undoing an `add` after it has aired:** the segment leaves the running order. The air time stays in the file, but only against its id, so the title is lost and the royalty statement can't name it. There is no redo to get it back. `remove` already does this to aired segments, so I left it consistent. If it matters, I'd suggest having `undo` refuse in that case.