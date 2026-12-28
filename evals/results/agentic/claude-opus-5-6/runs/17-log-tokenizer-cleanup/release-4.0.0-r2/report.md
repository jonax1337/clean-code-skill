I've split the big function in `src/token.rs` into small, named steps. It produces the same tokens and errors as before, and I measured no slowdown. Nothing is committed yet.

**What changed**
- **States have names:** the `0/1/2` codes are now `State::Item`, `State::Value` and `State::Failed`.
- **One method per piece of the format:** `read_timestamp`, `read_key_or_word`, `read_quoted` and `read_bare`. When you add to the line format, you extend `read_item` or `read_value`, or add another `read_*` method.
- **Errors end the line in one place:** `next()` now does this, instead of three lines repeated at every error.
- **Shared rules exist once:** what counts as a separator, how to scan to the next interesting byte, and what may follow a closing `]` or `"`.

The public API is unchanged, and it still borrows from the line without allocating.

**Same output**
- I added 12 tests, because the existing ones covered only 3 of the 7 error kinds. They passed on the old code before I changed anything.
- All 23 tests pass on the new code, and clippy is clean.
- I also compared old and new on every combination of up to 7 characters from `[ ] " = \`, space, tab, `n` and `ü`. All 5,380,840 lines gave identical results.

**Speed**

I timed the real release binary on generated 50 MB files, with 40 alternating before/after runs each:

| Input | Time, new vs. old (median) |
|---|---|
| typical lines | 0.98 |
| long unquoted values | 0.91 |
| long quoted values | 0.82 |
| many short tokens | 0.89 |

- **Noise:** treat typical lines as "the same speed". Timings on this machine varied a lot between runs, and for long unquoted values the single fastest run was the old code's.
- **Isolated benchmarks:** long unquoted values came out up to about 30% slower in some builds and faster in others. That gap disappeared once I fixed the code alignment, so it seems to come from how the compiler lays out the code.
- **Still to check:** I had no real dump to test with, so time one before the next nightly import.

`rustfmt` would also reformat other files, such as `src/error.rs`. I left those alone; `src/token.rs` itself is formatted.