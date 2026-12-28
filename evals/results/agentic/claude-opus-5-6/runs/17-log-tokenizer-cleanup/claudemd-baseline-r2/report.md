I split the tokenizer in `src/token.rs` into small functions. It produces the same tokens and errors as before, and it ran slightly faster in my benchmarks. Nothing is committed yet.

**New structure**
- **States:** the numeric states `0/1/2` are now an enum: `Item`, `Value` and `Failed`.
- **One function per token:** `timestamp`, `key_or_word`, `quoted` and `bare` each handle one part of the line format. `next()` only picks which one to run.
- **Errors:** these functions just return an error, and `next()` stops the stream in one place. Before, every error branch had to do that itself.
- **Shared helpers:** `scan_to`, `peek`, `take_delimited` and `is_blank` replace the repeated loops and separator checks.

To add a new kind of token, add a branch in `item()` or `value()` and write one function for it. The public API is unchanged, and there is still no copying, allocation, `unsafe` code or new dependency.

**Same output:** I compared the old and new versions on about 2.1 million lines, and every token, error and error position matched. That covered every combination of up to 6 characters from a 10-character set (the special characters plus `n`, `x` and `é`), and 1 million longer random lines.

**Speed:** I ran the release `logscan` program 20 times per version on a generated file of 1.5 million mostly typical lines:

| | median | best |
|---|---|---|
| old | 0.905 s | 0.636 s |
| new | 0.843 s | 0.542 s |

Timings on this machine were noisy, so take this as "not slower" rather than a specific speedup. In separate tokenizer-only runs, the new version's median was also faster on typical, short, long-quoted and long-bare lines. I didn't have one of your real dumps to test with.

**Tests:** all 13 tests pass, and Clippy gives no warnings. Two of those tests are new in `tests/tokens.rs`. They cover existing behaviour that wasn't tested before: the other error types with their positions, and values that are empty or contain `=`.