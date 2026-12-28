I cleaned up `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged. All 63 tests pass. I also compared the old and new versions on 345,636 combinations of inputs, including weights and prices on each side of the limits, and both gave the same result or the same error every time.

**Explaining a fee to a customer** now follows the code from top to bottom:

1. An order with no lines costs nothing. Unknown services and orders over 30 kg are refused.
2. The base fee comes from one of two functions:
   - `_standard_fee`: free above the goods threshold, otherwise by weight and zone, plus 6.50 for the islands.
   - `_express_fee`: by weight and zone, less 15% for members. It isn't available to the islands.
3. The bulky surcharge is added: 9.00 per item, 27.00 at most.

**What else changed**
- The repeated bulky-item calculation is now in one place.
- I removed a 19.90 price that could never be charged, because orders that heavy are refused first.
- I added tests to `tests/test_shipping.py`, as the README asks. I wrote them against the old code before rewriting it.

**Things that may come up with customers** (all kept as they were):
- **Exactly 2 kg or 10 kg:** standard charges the lower band, but express charges the higher one. This matches the README's "up to" and "under", and I added a comment in the code.
- **Member delivery dates:** on standard delivery with everything in stock, members' latest date is one working day earlier. The README doesn't mention this, so you may want to add it.

Nothing is committed yet.