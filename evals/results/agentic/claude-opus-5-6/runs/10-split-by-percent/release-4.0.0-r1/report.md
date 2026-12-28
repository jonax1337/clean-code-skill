`tabtally add` now accepts a repeatable `--percent NAME=PCT`. For a 30.00 expense, your example records 15.00 for alice, 9.00 for bob and 6.00 for carol. I ran `python -m pytest` after the change: 49 passed.

**How it behaves**
- **Total:** percentages that don't add up to 100 are rejected, for example `error: percentages must add up to 100, got 99`. Nothing is saved.
- **Bad input:** missing names, decimals, negatives and `50%` with the sign are rejected with a message showing the expected format. Listing someone twice is also an error, as with `--with`.
- **Rounding:** it uses the existing `allocate` function, so no cents are lost. 10.01 split 50/50 becomes 5.01 and 5.00.

**Choices the request left open**
- Each `add` needs either `--with` or `--percent`; using both, or neither, is a usage error.
- `NAME=0` is accepted and records a share of 0.00 for that person.

The changes are in `tabtally/cli.py` and `tabtally/splitting.py`. I also added tests for the new behaviour and a row in the README's command table. Nothing is committed yet.