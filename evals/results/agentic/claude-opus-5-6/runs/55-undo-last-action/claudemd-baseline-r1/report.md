I added `undo`: each time a producer types it, it takes back one more change, and the reply names the command it reversed, such as `Undid: remove 2 3`. All tests and the typecheck pass, and I tried it in the real editor on a copy of the Late Shift show.

- **One command is one step:** `remove 2 3` or `opener` comes back whole, not segment by segment.
- **Only real changes count:** `undo` skips `select`, `show`, mistakes, and commands that changed nothing, such as moving the top segment up. When there are no changes left, it says "There is nothing to undo".
- **Broadcast records are kept:** aired times that playout reported after the change stay, so the royalty statement isn't affected. The ids of segments taken out by `undo` are never reused.
- **The cursor goes back too:** a retried `add` lands in the right place. If the producer has since selected another segment that is still in the running order, the cursor stays there.
- **Saving works as before:** the show file is saved after each undo.

There are two limits:
- The undo history is only kept while the editor is open, so after a restart or crash you can't undo earlier changes.
- There is no `redo`, so if a producer undoes one step too many, they have to make that change again by hand.

The main code is in `src/history.ts`, with tests in `test/undo.test.ts`. I also added `undo` to the README. Nothing is committed yet.