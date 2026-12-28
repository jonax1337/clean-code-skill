I split the tokenizer in `src/token.rs` into small pieces. It produces the same tokens and errors, and I couldn't measure a slowdown beyond build-to-build noise.

**New layout**
- `next()` only picks what to do based on the current state, and stops the stream after an error. That rule used to be repeated at every error site.
- The numeric states `0`, `1` and `2` are now `Field`, `Value` and `Failed`.
- Each token shape has its own method: `timestamp`, `quoted`, `key_or_word` and `bare`.
- `closing_bracket` and `closing_quote` only scan bytes, so a new escape is a one-line change in `closing_quote`.
- The "a space or tab must follow" check for `]` and `"` now exists once, in `close_delimited`.

**Same behavior**
- The old and new tokenizers gave identical results on 24.4 million lines: every string up to 7 characters from the significant characters, plus 3 million random longer ones.
- I added 4 tests to `tests/tokens.rs` covering every error type with its position, empty values, and delimiters inside words. They passed on the old code first.
- All 15 tests and clippy pass.

**Speed**

These are the release `logscan` binaries on 200 MB of one repeated line, best of 9 runs:

| Line shape | New vs. old |
|---|---|
| typical | +6.0% |
| long quoted value | −0.7% |
| many short pairs | +0.2% |
| words only | +2.8% |

I rechecked the typical line on 50 MB, best of 25 runs. The new code was 4.5% slower, but an **unchanged copy of the old code**, built from another folder, was 7.1% slower. So differences of this size can't be pinned on the refactor on this machine, though that also means I can't rule out a few percent. Before relying on it for the nightly import, time both versions on a real dump on the machine that runs it.

Be careful when changing this file later: my first split looked tidy but was about 18% slower on some line shapes in a microbenchmark. Time any restructuring as well as testing it.

Nothing is committed.