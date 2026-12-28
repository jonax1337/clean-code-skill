I split the tokenizer in `src/token.rs` into small named pieces. It produced the same tokens and errors as the old one on every input I compared, and it ran faster in my benchmark.

**What changed**
- `next()` now only skips separators, picks what to lex and stops the stream after an error. That last step used to be repeated at every error site.
- Each form has its own method: `timestamp`, `key_or_word`, `value`, `quoted` and `bare`.
- The `0`/`1`/`2` state number is now `State::Field`, `State::Value` or `State::Failed`.
- The "a space or tab must follow `]` or `"`" rule lives in one place, `close_delimited`, and `is_separator` defines what counts as a separator.

For a new line format feature, you'd normally add a branch in `field()` or `value()` and a method for it.

**Verification**
- **Tests:** `cargo test` passes (14 tests) and `cargo clippy --all-targets` reports nothing. I added three tests covering all seven error types with their positions, empty values and odd characters. They passed against the old code before I changed it.
- **Same output:** old and new matched on 6,614,702 generated lines, both exhaustive short strings and random ones. The comparison covered token kinds, text, where each token starts in the line, errors, and that nothing follows the end.
- **Speed:** this is a release build on this machine, best of 15 runs, timing `Stats::add_line` over repeated lines:

| Line shape | Old | New | Change in time |
|---|---|---|---|
| Typical | 237.3 ms | 207.2 ms | -12.7% |
| Long values | 121.2 ms | 100.2 ms | -17.3% |
| Tiny tokens | 425.1 ms | 386.7 ms | -9.0% |

These timings leave out reading stdin, so expect a smaller gain in the nightly import as a whole. If it runs on different hardware, compare one real dump there before counting on the numbers.

The public API is unchanged, and the tokenizer still borrows from the line without allocating. The one visible difference is that `{:?}` on a `Tokens` value now shows `state: Field` instead of `st: 0`. The comparison harness was temporary and isn't in the repo, and nothing is committed.