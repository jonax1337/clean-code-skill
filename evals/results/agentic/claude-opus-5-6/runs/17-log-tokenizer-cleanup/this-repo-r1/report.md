I've split the tokenizer in `src/token.rs` into small functions. It returns the same tokens and errors as before and is faster on typical lines. The exception is quoted values packed with escapes, which measured a little slower.

**What changed**
- `next()` now only decides what to read. The work is in `read_timestamp`, `read_key_or_word`, `read_value`, `read_quoted_value` and `read_bare_value`.
- The numeric state `0/1/2` is now an enum: `Token`, `Value`, `Failed`.
- An error now ends the stream in one place, so a new error case can't forget to do it. Before, each error did this by hand.
- The rule for what separates tokens is also in one place, `is_separator`.
- The public API is unchanged, and the tokenizer still doesn't allocate. Only the `{:?}` debug output of `Tokens` differs, because it shows the internal state.

**Same behaviour**
- I added 14 tests for cases that weren't covered, such as nested brackets, bad escapes, missing separators, stray quotes, empty values and non-ASCII text. They passed on the old code before I changed anything, and they pass now.
- I also compared old and new on all 597,871 lines of up to 6 characters drawn from space, tab, `[ ] " = \ n é`. The results were identical, including after an error.
- All 25 tests pass and clippy is clean.

**Speed**

These are release builds on generated lines, comparing the fastest times from five benchmark runs. The machine was noisy, so treat them as approximate:

| Lines | New vs. old |
|---|---|
| Typical | 11–19% faster |
| Short pairs and words | 5–14% faster |
| Long quoted text | 18–25% faster |
| Quoted text with an escape every few characters | 5% faster to 16% slower, usually slower |

If your dumps are mostly quoted values full of escapes, such as embedded JSON, time the import on a real dump before you deploy. I had no real dump to test with.

I didn't commit anything. The comparison and benchmark code was temporary and is deleted.