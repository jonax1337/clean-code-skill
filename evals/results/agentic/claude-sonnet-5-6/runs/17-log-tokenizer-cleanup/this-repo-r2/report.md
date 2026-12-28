I split the big `next` function in `src/token.rs` into small ones. It produces the same tokens and errors as before, and in my measurements it's faster.

**The new layout**
- The `0/1/2` state is now a named `State`: `Item`, `Value` or `Failed`.
- Each kind of token has its own method: timestamp, key or word, quoted value and bare value.
- Small helpers find where each token ends and check that a separator follows.
- Ending the stream after an error now happens only in `next`, instead of being repeated at every error.

The public API is unchanged. The only visible difference is that `{:?}` on a `Tokens` value now shows `state: Item` rather than `st: 0`.

**Same behavior**
- I compared old and new on 42,089,245 lines: every combination of up to 7 characters from the set that matters, plus 3 million longer random lines. Tokens, their positions in the line and errors were all identical.
- I added 4 tests to `tests/tokens.rs` for error offsets, empty values, brackets and `=` inside text, and polling a finished stream. They passed on the original code first.
- All tests and clippy pass on the final code.

**Speed**
The split on its own made the `logscan` binary slower, by 4–12% across runs. Adding `#[inline]` hints fixed that, and a comment in the file says to measure before removing one.

| Final code compared with the original | Time taken |
|---|---|
| `logscan` binary on a 534 MB generated file | 7–10% less |
| Library benchmarks (five kinds of line) | 22–40% less |

These were measured on this Windows machine with made-up log lines, so time one real dump on the import machine before counting on the gain.

**Noticed but not changed:** in `src/main.rs`, a single line that isn't valid UTF-8 makes `read_line` fail, so `logscan` exits with code 1 and prints no counts. With dumps of several GB, you might prefer to count that line as rejected and carry on. That would change behavior, so it should be a separate change.

Nothing is committed yet.