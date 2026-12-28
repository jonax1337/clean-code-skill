I've split the big function in `src/token.rs` into small methods. In my comparisons it produces the same tokens and errors as before, and I found no slowdown.

**What changed**
- `0/1/2` is now a named state: `Item`, `Value` or `Failed`.
- Each kind of token has its own method: `timestamp`, `key_or_word`, `quoted` and `bare`.
- The repeated "mark as failed and jump to the end" code is now one check in `next()`. A method just returns `Err(...)`.
- The "only a space, tab or end of line may follow" rule, used after `]` and a closing quote, is now in `end_delimited`.

The public API is the same. To add something to the line format, you'd usually add a method and a `match` arm in `item` or `value`.

**Same tokens and errors**
I compared old and new on about 39 million lines (every combination up to 7 characters from a 12-character set covering the delimiters) and 3 million random longer lines. Tokens, errors, where each token points into the line, and behaviour after the end or an error all matched.

**Speed**
Tokenizer-only timings, best of 15 runs:

| Line type | New time compared with old |
|---|---|
| Typical | 10% less |
| Long quoted values | 29% less |
| Many short pairs | 4% less |
| Words and bare values | 16% less |

I also ran both release binaries six times each on a 342 MB generated dump. The counts they printed were identical. Run times varied too much (1.9–3.9 s) to show a difference either way, with both medians around 3.1 s. So don't expect the nightly import to get noticeably faster. These were synthetic lines on this Windows machine, so timing one real dump on the import host would be worth doing.

**Tests**
I added three tests to `tests/tokens.rs`, covering each error type with its position, empty values, and `[` or `=` inside plain text. They passed on the old code before the rewrite. All tests pass on the new code, and `cargo clippy` reported nothing.

Nothing is committed.