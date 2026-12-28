`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person, as an alternative to `--with`. All 51 tests pass, including the new ones for this option.

```console
python -m tabtally add --paid-by alice --amount 80.00 --description Hotel --percent alice=50 --percent bob=30 --percent carol=20
```

- **Total:** if the percentages don't add up to exactly 100, you get an error showing the actual total, and nothing is saved.
- **Rounding:** shares always add up to the full amount. Leftover cents go to the shares with the largest remainders, and to the person listed first on a tie.
- **Rejected input:** decimals, negative numbers, a `%` sign, a missing name, or the same person listed twice.
- **`--with` and `--percent`:** each expense must use one or the other, not both.
- **0%:** `bob=0` is allowed and gives Bob a share of 0.00. If you'd rather reject it, that's a small change.

The parsing and splitting are in `tabtally/splitting.py`, the option is in `tabtally/cli.py`, and I added it to the README. The saved file format is unchanged. Nothing is committed.