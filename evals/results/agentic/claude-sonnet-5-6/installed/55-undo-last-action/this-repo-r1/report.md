I added the `undo` command. Each `undo` takes back one more change, and the reply names it (for example, `Undid: remove 1 3`) so the producer can check it was the right one. All 23 tests and the type check pass, and the 6 new tests fail without the change.

**How it behaves:**
- **One typed command is one step.** A single `undo` reverses a whole `opener` or a multi-segment `remove`.
- **Only running order changes count.** `show`, `select`, mistyped commands and moves that go nowhere are skipped. The cursor goes back to where it was before the undone command.
- **The broadcast record is untouched.** `undo` never changes what playout reported as aired, and a new segment never reuses the ID of an undone one.
- **It's saved like any other change**, so the show file matches what's on screen.
- **There's no redo**, and `undo 3` is rejected with `Usage: undo` rather than guessing what was meant.

**Two limits to know about:**
- **Restarts clear the history.** After a crash or restart the running order is still there, but earlier changes can't be undone. Keeping the history would mean storing it on disk.
- **Undoing an `add` after the segment has aired removes it from the show file.** The aired time and ID stay, but its title and type are lost, which could matter for the royalty statement. `remove` already does this today. If aired segments should be protected, I'd handle both commands together.

I also added `undo` to the README. Nothing is committed yet.