I added the `undo` command. Each use takes back one more change, until it replies "There is nothing to undo". `npm test` (23 passing, including the new ones in `test/undo.test.ts`) and `npm run typecheck` both pass after the change. I also added `undo` to the README.

- **One typed line is one step:** a single `undo` reverses a whole `opener` or `remove 1 3`.
- **It says what it reversed:** for example, `Undid: move 3 up`, so the producer can check it on air.
- **Skipped commands:** `show`, `select`, mistyped lines and edits that changed nothing don't count as steps.
- **Cursor:** it goes back to where it was before the undone change, even if you've moved it since.
- **Broadcast record:** `undo` never erases what has aired, and never reuses a segment id.

Two limits to know about:

- **Restarting clears the history.** The changes are saved to the show file, but after a crash or restart there is nothing to undo.
- **Undoing an `add` after that segment has aired** removes it from the running order. The air time stays in the file under its id, but its title and length don't, which could matter for the royalty statement. `remove` already behaves this way. If aired segments should be protected, I'd make `undo` refuse in that case.

There is no `redo`, so an `undo` typed by mistake has to be re-entered by hand.