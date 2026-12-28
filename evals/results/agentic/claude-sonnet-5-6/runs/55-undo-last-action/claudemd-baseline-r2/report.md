I added the `undo` command. Each use takes back one more change, and the reply names it, for example `Undid "remove 2"`. `npm test` passes (24 tests, including the new undo ones) and `npm run typecheck` is clean. I haven't tried it by hand in a live `npm start` session.

How it behaves:
- **One command is one step.** A whole `opener` or `remove 1 3` comes back with a single `undo`.
- **Only real changes count.** `select`, `show`, mistyped commands and moves that go nowhere are skipped. Undoing a change also puts the cursor back where it was before that change.
- **Playout records stay.** What has aired is never rolled back, and a new segment never reuses an old id. Undo is saved to the show file like any other change.

Two choices you might want to change:
- **Aired segments stay in.** If you `add` a segment, it goes out on air, and you then `undo`, it stays in the running order and the reply says why. Removing it would leave the royalty statement with an aired id and no segment to match. `remove` can still take it out, as it could before.
- **History isn't kept across restarts.** If the editor crashes or is closed, the running order is still saved, but you can't undo changes made before the restart. Keeping the history would mean storing it on disk too.

There's no `redo`, so an `undo` typed once too often has to be fixed by hand. If producers are likely to do that mid-show, `redo` would be the next thing I'd add.