I've added `undo` and the checks pass; I'm writing up the summary now.

I added `undo`: it takes back the last change to the running order, and typing it again goes back one more. `npm test` passes (27 of 27) and `npm run typecheck` reports no errors.

**What a producer will see**
- One typed line is one undo step, so `opener` or `remove 1 3` comes back in one go.
- The reply names what was reversed, for example `Undid "remove 1 3"`.
- Commands that changed nothing in the running order, such as `show`, `select` or a mistyped line, are skipped.
- The cursor goes back to where it was before that change.
- The restored running order is saved to the show file like any other change.

**What undo leaves alone**
- **The playout record:** what has aired stays recorded.
- **Ids:** an undone segment's id is never reused, because playout identifies segments only by id.
- **Aired segments:** if undoing an `add` or `opener` would remove something that has already aired, that segment stays and the reply says so. The royalty statement is made from the playout record, so I didn't want undo to drop it. The plain `remove` command can still take it out, as before. If you'd rather `undo` removed it too, that's a small change.

Undoing a `rename` or `length` change still applies to a segment after it has aired.

**One limit for live use:** the undo history is kept only while the editor is open. If the laptop crashes, the running order is still saved, but you can't undo changes made before the restart. Keeping the history across restarts would mean storing it on disk, which I can add if you want.

The new tests are in `test/undo.test.ts`, and I added `undo` to the README. Nothing is committed.