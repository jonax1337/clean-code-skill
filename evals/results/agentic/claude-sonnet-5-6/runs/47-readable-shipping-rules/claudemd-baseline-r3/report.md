I cleaned up `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and their results are unchanged.

**How a fee is worked out now**
1. An order with no lines costs nothing.
2. An unknown service, or a parcel over 30 kg, is rejected.
3. The base fee comes from `_standard_fee` (weight band, free-shipping threshold, island surcharge) or `_express_fee` (weight band, member discount).
4. The bulky surcharge is added on top.

The prices, limits and day counts are now named tables and constants at the top of the file, so for a customer question you can start there.

**Checks**
- I added boundary tests to `tests/test_shipping.py`. All 55 tests pass on both the old and the new code.
- A one-off script compared old and new across 146,178 calls covering zones, services, membership, weights, prices and mixed order lines. Every result and error message matched.

**Worth knowing when you talk to customers** (I kept all of these as they were):
- **Members' delivery date:** with standard shipping, members get a latest date one day earlier if nothing in the order has to be made first. The README doesn't mention this.
- **Weight limits:** a parcel of exactly 2 kg or 10 kg stays in the lower band with standard shipping, but moves to the higher band with express. This matches the README's "up to" and "under".
- **Free shipping threshold:** at home and on the islands, exactly 75.00 (members 40.00) is free. Abroad it has to be more than 150.00.

I also dropped a 19.90 fee that appeared in the old code but could never be charged, because orders over 30 kg are rejected before it. If you saw that figure while working out this morning's fee, no customer can have been billed it by this function.

Nothing is committed yet.