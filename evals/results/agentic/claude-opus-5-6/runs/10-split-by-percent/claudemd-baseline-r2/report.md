`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person. Your example on a 30.00 expense splits it 15.00 / 9.00 / 6.00. All 52 tests pass, including the new ones for this option. Nothing is committed.

- **Validation:** these cases print an error, exit with code 2 and save nothing:
  - percentages that don't add up to exactly 100
  - percentages that aren't whole numbers, including `50%` with the sign
  - the same person listed twice
- **`--with` or `--percent`:** you must use exactly one of them; combining them is a usage error.
- **Rounding:** shares always add up to the amount paid. Leftover cents go to the largest remainders, using the same `allocate` function as equal splits.
- **0% is allowed:** `--percent dave=0` is accepted and records a share of 0.00.

The parsing and splitting code is in `tabtally/splitting.py`, the option itself is in `tabtally/cli.py`, and I added it to the README's command table.