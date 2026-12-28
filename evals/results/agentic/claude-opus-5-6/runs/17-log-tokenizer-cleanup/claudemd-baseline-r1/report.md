The tokenizer in `src/token.rs` is now split into small functions. It produces the same tokens and errors as before, and it was no slower in any benchmark.

**What changed**
- **Named states:** the `0/1/2` state number is now an enum, `Item`, `Value` and `Failed`.
- **Short `next()`:** it looks at the first byte and calls one function per piece of the line format: `timestamp`, `key_or_word`, `quoted_value` or `bare_value`. A new kind of token usually means one new match arm and one new function.
- **Errors in one place:** the functions just return an error, and `next()` ends the stream. Before, about ten places each had to do that by hand.
- **Shared rules:** "what counts as a separator", "a separator must follow a closing `]` or `\"`" and "no quotes inside unquoted text" are each written once.

The public API is unchanged. Only the `{:?}` output of the `Tokens` iterator itself differs, because its private state field changed.

**Same output**
- I compared old and new on every line of up to 7 symbols from a 9-symbol alphabet (the special characters, space, tab, a letter and `é`), plus 2 million random longer lines. There were no differences.
- I added two tests to `tests/tokens.rs` for behaviour that wasn't covered: empty values and values containing `=`, and error positions, including four error types that had no test.
- All 13 tests pass, and clippy reports no warnings.

**Speed**

| Input | New time vs old (median, 3 runs) |
|---|---|
| Typical lines | about 7% less |
| Short lines | 1–3% less |
| Plain words | about 15% less |
| Long quoted values | about 24% less |

My first version was slightly slower on short lines, so I tuned it. That is why a few functions have `#[inline]` and `skip_separators` uses a local variable; keep those if you edit there.

For the full `logscan` program on a generated 175 MB dump, the median was about the same (0.94 s vs 0.95 s), with identical counts. I haven't run it on your real dumps. The benchmark and comparison code was temporary and is deleted, and nothing is committed.