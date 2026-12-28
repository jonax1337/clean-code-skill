`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person. Your 50/30/20 example on a 30.00 expense gives shares of 15.00, 9.00 and 6.00. The full test suite passes (54 tests), including new ones for this option. Nothing is committed.

- **Validation:** You get an error and nothing is saved if:
  - the percentages don't add up to 100
  - a percentage isn't a whole number
  - someone is listed twice
- **Choosing a split:** `add` needs either `--with` or `--percent`, and using both is an error. You didn't specify this, but mixing equal and percentage shares had no clear meaning.
- **Rounding:** Shares always add up to the exact amount. Leftover cents go to whoever's share was rounded down the most, using the same rounding code as equal splits.
- **Zero percent:** `NAME=0` is accepted, and that person is recorded with a 0.00 share.

The split logic is in `tabtally/splitting.py`, the option itself is in `tabtally/cli.py`, and I added a row for it to the README's command table.