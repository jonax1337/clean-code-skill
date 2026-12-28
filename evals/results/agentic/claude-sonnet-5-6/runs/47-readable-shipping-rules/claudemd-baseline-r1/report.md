I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and their results haven't changed.

**To explain a fee**, read `shipping_fee` from the top:
1. Take the base fee for the zone and weight, from the two tables at the top of the file.
2. For standard shipping, drop it to zero if the order is large enough, then add 6.50 for the islands.
3. For express, take 15% off for members.
4. Add the bulky surcharge: 9.00 per item, at most 27.00.

Empty orders, unknown services, orders over 30 kg and express to the islands are handled as special cases.

**Checks**
- I added `tests/test_shipping_rules.py`, covering the weight and price boundaries and the special cases. It passed against the old code first.
- The full suite, 65 tests, passes on the new code.
- A one-off script compared the old and new versions of both functions, including error types and messages. All 524,160 results were identical.

**Things that may surprise a customer.** I kept these as they were:
- **Members' delivery date:** for standard orders with no lead time, members get a latest date one day earlier. The README doesn't mention this.
- **Exactly 2 kg or 10 kg:** standard charges the lower band, but express charges the higher one. The README table says the same.
- **Free-shipping threshold:** at home and on the islands, goods of exactly 75.00 (members 40.00) ship free. Abroad, exactly 150.00 still pays, and it has to be more than that.

Nothing is committed.