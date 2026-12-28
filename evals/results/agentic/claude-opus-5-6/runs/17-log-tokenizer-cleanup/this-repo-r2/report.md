I split the tokenizer in `src/token.rs` into small functions. It produces the same tokens and errors as before, and it's no slower.

**What changed**
- `next()` now only picks what to read and stops the stream after an error. The numeric state `0/1/2` is a private enum: `Token`, `Value`, `Failed`.
- Each part of the line format has its own function: `timestamp`, `key_or_word`, `quoted_value` and `bare_value`. To add a token kind that starts with its own character, add a line to the `match` in `token()` and one new function.
- The space-or-tab check, the "separator must follow" check and the error handling each exist once instead of being repeated in every branch.
- The public API is the same, and there are still no allocations. The only visible difference is that printing a `Tokens` with `{:?}` shows `state: Token` instead of `st: 0`.

**Same tokens and errors**
- I added 20 tests to `tests/tokens.rs`, covering every error kind with its position, plus empty values, escapes and non-ASCII text. They passed on the old code before I changed anything.
- After the refactor, all 31 tests pass and clippy reports nothing.
- I also ran old and new side by side on 22 million generated lines: every combination of up to 7 characters from `[ ] " = \ space tab n x é`, both as a line and inside a quoted value. Every token, error and position matched.

**Speed**

This is the median of 60 alternating release-build runs per version, on generated lines held in memory:

| Lines | Old (MB/s) | New (MB/s) |
|---|---|---|
| typical | 252 | 259 |
| many short tokens | 106 | 125 |
| long values | 609 | 636 |
| malformed | 232 | 246 |

The timings are noisy, so read them as "not slower" rather than as a speedup. In the best runs, long values were level (912 old, 907 new). I didn't run it on a real dump, so time one before the next nightly import if you want to be sure.

I deleted the comparison and benchmark code, which lived outside the repo. `cargo fmt --check` already failed before my change because the project uses longer lines than the default, so I kept your style and didn't reformat. Nothing is committed yet.