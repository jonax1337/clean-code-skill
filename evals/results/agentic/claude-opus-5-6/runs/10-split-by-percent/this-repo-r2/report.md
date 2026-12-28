`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person. On a 30.00 expense, your example (50/30/20) gives alice 15.00, bob 9.00 and carol 6.00.

All 57 tests pass. The five new CLI tests failed when I took the code change out. I didn't check that separately for the new unit tests. No linter or type checker is configured, so I ran neither.

- **Splitting:** the new code is in `tabtally/splitting.py`. It uses the existing `allocate` function, so shares always add up to the amount paid. Leftover cents go to the largest remainders.
- **Errors:** these are rejected with exit code 2, and nothing is saved:
  - totals other than 100, for example `error: percentages must add up to 100, not 80`
  - values that aren't whole numbers, including `50%` with the percent sign
  - values outside 0 to 100
  - a missing name or `=`
  - a person listed twice
- **README:** the command table has a new row for the option.

Your request left two things open, and I chose:
- **`--with` and `--percent` can't be combined:** `add` needs exactly one of them. Leaving out both is still an error, but the message now names both options.
- **`NAME=0` is accepted:** that person is recorded with a zero share, so they still show up in `balances`.