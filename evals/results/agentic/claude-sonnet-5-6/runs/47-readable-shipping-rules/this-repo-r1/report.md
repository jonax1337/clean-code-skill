I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged. A fee now reads in this order:

1. **No lines:** the fee is 0.
2. **Refusals:** an unknown service is rejected, and anything over 30 kg goes to freight.
3. **Base fee:** looked up by zone and weight.
    - **Standard:** it drops to 0 if the order qualifies for free shipping, then the islands add 6.50.
    - **Express:** members get 15% off. The islands are refused.
4. **Bulky items:** 9.00 each is added, up to 27.00.

The prices, thresholds and delivery windows are now named values at the top of the file, so you can check them against a customer's order without tracing the code. For example, a member's express parcel at home, under 2 kg with one bulky item, is 11.90 − 1.78 + 9.00 = **19.12**.

**Checks**
- I added tests to `tests/test_shipping.py` for the weight limits, free-shipping thresholds, surcharges, errors and delivery windows. All 76 tests passed on the original code and again after the rewrite.
- I also ran the old and new functions side by side over 483,840 combinations of inputs, including error messages, with 0 differences. That script and the copy of the old file are in a `baseline` folder next to the repo, which you can delete.

**Worth knowing if a customer asks**
- **Member delivery:** on standard delivery, members get a latest date one working day earlier, unless something has to be made first. The README doesn't mention this.
- **Weight limits:** a parcel of exactly 2 kg or 10 kg falls in the cheaper band for standard, but the dearer one for express. This matches the README's table ("up to" and "under").
- **Empty orders:** an order with no lines gets a fee of 0 even if the service name is misspelled. I kept that as it was.

Nothing is committed.