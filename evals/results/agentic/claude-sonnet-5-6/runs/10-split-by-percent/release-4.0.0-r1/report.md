`tabtally add` now accepts `--percent NAME=PCT`, for example `--percent alice=50 --percent bob=30 --percent carol=20`. All 51 tests pass with `python -m pytest`, including the new ones for this option. A manual run splitting 10.01 at 50/30/20 gave balances of +5.00, -3.00 and -2.00, which add up to zero.

**How it behaves**
- **Total:** if the percentages don't add up to 100, you get `error: percentages must add up to 100, not 90` and nothing is saved.
- **Rounding:** leftover cents are handled by the existing `allocate` function, so shares always add up to the amount paid.
- **Invalid input:** decimals, negative numbers, a `%` sign or a missing name are rejected. So is listing the same person twice.
- **`--with` or `--percent`:** each `add` needs one of them, and they can't be combined.
- **0%:** this is allowed, and records that person with a share of 0.00. If you'd rather reject it, it's a small change.

The new logic is in `tabtally/splitting.py`, where the equal and percentage splits now share the duplicate-name check. I also updated `cli.py`, the README's command table and the tests. The expense file format is unchanged. Nothing is committed.