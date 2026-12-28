I split the tokenizer into small functions. It produces the same tokens and errors as before, and in my tests it's faster than the original.

**The new shape of `src/token.rs`**
- `next` is now about ten lines: it picks what to read based on the state and stops the stream after an error. That stop logic used to be repeated at every error site.
- The magic `st: u8` (0, 1, 2) is now a `State` enum: `Item`, `Value`, `Failed`.
- Each thing on a line has its own method: `timestamp`, `key_or_word`, `quoted_value` and `bare_value`. To extend the line format, add or change one of these.
- The "only a space, tab or end of line may follow `]` or a closing quote" rule now lives only in `close_delimited`, and "what counts as a separator" only in `is_separator`.

The public API is unchanged.

**Same behavior**
- I added three tests to `tests/tokens.rs` covering error cases and edge cases that had none. They passed on the old code before I changed anything.
- Old and new gave identical tokens and errors on every string of up to 7 characters from a 12-character set of delimiters and ordinary characters (about 39 million), plus 3 million random longer lines.
- `cargo test` and `cargo clippy --all-targets` pass.

**Speed**
- On a generated 412 MB file, the release `logscan` binary went from 2.10 s to 1.76 s (best of 12 runs each), with the same printed counts.
- My first version of the split was slightly slower in places. The `#[inline]` hints and the local cursor in the whitespace-skipping loop fixed that, so keep them, and re-time if you change them.
- These timings are from this machine with made-up log lines. Time one real dump before counting on the 16% for the nightly import.

`rustfmt` with default settings would reformat code that's already in the repo, which appears to use a width of 120, so I formatted `token.rs` to match. A `rustfmt.toml` with `max_width = 120` and `use_small_heuristics = "Max"` would make that automatic; I didn't add one.

Nothing is committed, and I removed the temporary comparison code.