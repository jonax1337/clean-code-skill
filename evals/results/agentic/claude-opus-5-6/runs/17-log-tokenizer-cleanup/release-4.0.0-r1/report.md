I split the tokenizer in `src/token.rs` into small, named pieces. It produces the same tokens and errors as before, and the release binary was no slower on any input I timed. Nothing is committed.

**What changed**
- **Named states:** the numeric `st` values 0, 1 and 2 are now `TokenStart`, `Value` and `Failed`.
- **Short `next()`:** it only decides what comes next. Each kind of token has its own method: `timestamp`, `key_or_word`, `quoted_value` and `bare_value`.
- **Errors handled once:** those methods just return an error, and `next()` stops the line. Before, that code was repeated at every error.
- **Shared rules in one place:** what counts as a separator, and the rule that a closing `]` or `"` must be followed by one.

For a new kind of token, you add a method and one line in `next()`. The public API is unchanged, and the tokenizer still doesn't allocate.

**Same output**
- I added 11 tests for behaviour I didn't find covered, such as empty values, non-ASCII text, bad escapes and misplaced quotes. They passed on the old code before I changed anything.
- All 22 tests pass now (19 tokenizer, 3 stats), and clippy reports no warnings.
- I also compared old and new on 4.4 million generated lines, covering every combination of the format's special characters up to 6 long. All matched, including error positions.

**Speed:** old and new `logscan` release binaries, about 100 MB per input, median of 15 runs:

| Input | Old | New |
|---|---|---|
| typical lines | 478 ms | 455 ms |
| long quoted values | 446 ms | 392 ms |
| quoted values with many escapes | 434 ms | 389 ms |
| short pairs | 973 ms | 954 ms |
| words and malformed lines | 1020 ms | 832 ms |

Read this as "not slower" rather than a promised speedup. In a separate benchmark of just the tokenizer, two identical copies of the old code differed by up to about 20%, and long quoted values without escapes sometimes measured about 10% slower. I used generated data, so time it once on one of your real dumps before the nightly run.

`cargo fmt --check` already failed on `src/error.rs` and the test files, so I left their formatting alone. `src/token.rs` is clean.