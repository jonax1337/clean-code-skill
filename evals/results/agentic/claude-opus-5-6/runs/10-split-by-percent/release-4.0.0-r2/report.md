`tabtally add` now accepts `--percent NAME=PCT`, repeated once per person. Splitting 30.00 with your example percentages makes the shares 15.00, 9.00 and 6.00. The full test suite passes (54 tests, 20 of them new).

**How it behaves**
- **Either `--with` or `--percent`:** each expense needs exactly one kind of split. Using both, or neither, is a usage error.
- **Rounding:** shares always add up to the amount paid. Leftover cents are handed out by the same `allocate` helper the equal split uses. For example, 10.01 split 33/67 gives 3.30 and 6.71.
- **Rejected input:** if the total isn't 100, someone is listed twice, or a percentage is malformed (`alice=33.3`, `alice=-5`, `alice=50%`), you get an `error:` message and exit code 2. Nothing is saved.
- **Zero is allowed:** `NAME=0` works and records a 0.00 share for that person.

The split logic is in `tabtally/splitting.py` and the option is wired up in `tabtally/cli.py`. I moved the existing check for people listed twice into a small helper so both kinds of split use it. I also added the option to the README command table. The expense file format is unchanged: it stores the resulting shares in cents, not the percentages.