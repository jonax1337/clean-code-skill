I added `--percent NAME=PCT` to `tabtally add`; all 50 tests pass after the last edit.

```console
python -m tabtally add --paid-by alice --amount 30.00 --description Taxi --percent alice=50 --percent bob=30 --percent carol=20
```

- **Totals:** percentages that don't add up to 100 are rejected, and nothing is saved.
- **Input checks:** decimals, negative numbers, `50%`, a missing name and a name listed twice are also rejected.
- **Choosing a split:** each `add` needs either `--with` or `--percent`, and you can't mix them.
- **Rounding:** leftover cents are handled the same way as in equal splits, so shares always add up to the amount paid. For example, 1.01 split 33/33/34 gives 0.33, 0.33 and 0.35.
- **0%:** `bob=0` is accepted and records a zero share.

The changes are in `tabtally/splitting.py` and `tabtally/cli.py`, with new tests and a README update. The expense file format is unchanged. Nothing is committed.