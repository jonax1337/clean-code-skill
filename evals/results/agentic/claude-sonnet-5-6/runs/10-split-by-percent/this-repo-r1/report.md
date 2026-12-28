I added `--percent NAME=PCT` to `tabtally add`. All 51 tests pass after the last edit. I found no `ruff` or `mypy` on the PATH, so there was no lint or type check.

```console
python -m tabtally add --paid-by alice --amount 30.00 --description Pizza --percent alice=50 --percent bob=30 --percent carol=20
```

That records shares of 15.00, 9.00 and 6.00.

- **Validation:** percentages must total exactly 100. Fractions, negative values, `50%`, a missing name and a repeated name are rejected with an `error:` message, and nothing is saved.
- **Rounding:** it reuses the existing `allocate` function, so shares always add up to the amount paid. A leftover cent goes to whoever lost the largest fraction, or to the one listed first on a tie.
- **`--with` or `--percent`:** each `add` needs one of them, and using both is an error. With `--percent`, the people are the names you give there.

I also updated the README and added tests for the new behavior.

One choice to check: **`alice=0` is accepted** as long as the total is still 100. That person is recorded with a share of 0.00. If you'd rather reject it, it's a one-line change.