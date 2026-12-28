`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person. All 51 tests pass (`python -m pytest`), including the new ones; I didn't run them against the old code, and no linter or type checker is configured in `pyproject.toml`.

```console
$ python -m tabtally add --paid-by alice --amount 30.00 --description Pizza --percent alice=50 --percent bob=30 --percent carol=20
```

That records shares of 15.00, 9.00 and 6.00.

- **Totals:** anything other than exactly 100 is rejected, for example `error: percentages must add up to 100, not 90`, and nothing is saved.
- **Rounding:** shares always add up to the full amount. Leftover cents go to the largest remainders, and on a tie to whoever is listed first.
- **Rejected input:** decimals, negative numbers, `50%`, a missing name or value, and the same person listed twice.
- **`--with`:** each expense uses either `--with` or `--percent`, not both. Equal splits work as before.

I also added a row for the option to the README's command table.

**One choice to check:** `NAME=0` is accepted, so someone can be listed with no share; they then show up in `balances` with whatever they're otherwise owed, possibly 0.00. If 0 should be an error instead, it's a one-line change.