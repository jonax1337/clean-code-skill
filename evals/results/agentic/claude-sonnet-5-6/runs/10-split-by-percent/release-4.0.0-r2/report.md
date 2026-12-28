`tabtally add` now accepts `--percent NAME=PCT`, so `--percent alice=50 --percent bob=30 --percent carol=20` on 30.00 records shares of 15.00, 9.00 and 6.00. I ran `python -m pytest` after the change: 51 passed (34 before).

**How it behaves**
- **Totals:** percentages that don't add up to exactly 100 are rejected with `error: percentages must add up to 100, not 90`, and nothing is saved.
- **Bad input:** decimals, negative numbers, a `%` sign, a missing name and the same person listed twice are also rejected.
- **`--with` or `--percent`:** each `add` needs one of them, and they can't be combined.
- **Leftover cents:** when percentages don't divide evenly, shares still add up to the full amount. For 1.01 split 33/33/34, the shares are 0.33, 0.33 and 0.35.
- **0%:** `name=0` is accepted and gives that person a share of 0.00. If you'd rather reject it, that's a one-line change.

The changes are mainly in `tabtally/splitting.py` and `tabtally/cli.py`, with new tests and a row in the README's command table. The saved file format is unchanged, since it already stores each person's share in cents. Nothing is committed.