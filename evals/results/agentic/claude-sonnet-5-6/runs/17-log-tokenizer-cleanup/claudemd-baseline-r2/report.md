I split the big `next()` in `src/token.rs` into one small method per part of the line format. Tokens and errors are the same as before, and the full import run isn't measurably slower.

**Structure**
- `next()` now only picks what to read based on the state, and handles the "stop after the first error" rule in one place instead of at every error.
- Each part of the format has its own method: `item`, `timestamp`, `key_or_word`, `value`, `quoted` and `bare`.
- The space/tab test and the "separator must follow `]` or `"`" check are each written once (`is_blank`, `after_closing`).
- The numeric state `0/1/2` is now `State::Item / Value / Failed`.

**Same behaviour**
- I compared old and new on 6,257,437 generated inputs, both exhaustive short strings and random longer lines. Tokens, errors, error positions and the borrowed slices all matched.
- I added two table tests to `tests/tokens.rs` covering error cases and edge cases, some of which had no test. They passed on the old code before I changed it, and all tests pass now. Clippy reports nothing.

**Speed**

My first version was 34–44% slower on lines with long values, so I changed the scanning loops to use slice `position` searches and measured again:

| Case | New time compared with old |
|---|---|
| Long words | about 70% less |
| Long bare values | about 30% less |
| Typical line | 6–16% less |
| Short tokens, long quoted values, long timestamps | roughly the same (between 11% less and 7% more) |
| Lines with errors | between 3% less and 7% more |

On a 403 MB generated file, the `logscan` binary took about 2.5 s with either version, with identical output. File reading and the rest of the program evidently hide most of the tokenizer's gains, so don't expect the nightly import to get noticeably faster.

These timings are from this Windows machine with made-up data. If the import runs on different hardware, time one real dump there before and after.

`cargo fmt --check` fails both before and after this change, and I didn't reformat the project. The comparison and benchmark programs are outside the repo in `/tmp/tmp.cJF7oGbWjD`, and nothing is committed.