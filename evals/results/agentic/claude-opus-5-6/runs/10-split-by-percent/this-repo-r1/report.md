`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person. For example, 30.00 split 50/30/20 is recorded as 15.00, 9.00 and 6.00. The full test suite passes (55 tests), and the five new command-line tests fail when I take the `cli.py` change out.

- **Splitting:** the new code is in `tabtally/splitting.py` and uses the existing `allocate`, so shares always add up to the exact amount. Leftover cents go to the largest remainders.
- **Rejected input:** these exit with code 2 and save nothing:
  - totals other than 100, for example `error: percentages must add up to 100, not 90`
  - fractions, negatives, `50%`, or a missing name or number
  - a person listed twice, with the same message as `--with`
- **README:** the command table has a row for the new option.

You didn't specify these cases, so I chose:
- **`--with` and `--percent` can't be combined.** You need exactly one of them. Leaving both out is still a usage error, but the message now names both options.
- **`NAME=0` is accepted.** That person is recorded with a 0.00 share.
- **Names containing `=` work.** The last `=` separates the name from the percentage.

`list` still doesn't show how an expense was split. The file stores only the resulting cents, not the percentages, so its format is unchanged. Nothing is committed yet.