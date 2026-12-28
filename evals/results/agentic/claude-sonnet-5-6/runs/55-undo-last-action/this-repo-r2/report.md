I added the `undo` command. Each `undo` takes back one more change, until it replies "There is nothing to undo". All 29 tests and the type check pass, including the new ones in `test/undo.test.ts`. I didn't run the new tests against the old code.

**How it behaves**
- **One typed line is one step.** `remove 1 2 3` or `opener` comes back with a single `undo`.
- **It says what it took back**, for example `Undone: remove 2`, so a producer can see straight away if they've gone one step too far.
- **Only real changes count.** `show`, `help`, `select`, mistyped commands and moves that go nowhere are skipped.
- **The cursor** goes back to where it was before the undone change.
- **The show file** is saved after an undo, like after any other change.
- **The airing record is never undone**, and segment ids are never reused.

I also added `undo` to the command table and explanation in the README.

**Limits**
- **No redo.** If someone undoes once too often, they have to make that change again by hand. A segment added again gets a new id.
- **History is lost on restart.** The show itself is still saved, but after a crash or restart there is nothing to undo.

**One decision for you:** if a segment was added, then went on air, `undo` can still take it out of the running order, just as `remove` can today. Its id and air time stay on record, but its title and length leave the show file. If your royalty statement needs those, `undo` should keep aired segments in place, and `remove` probably should too. I can make that change if you like.