I've cleaned up `shipping_fee` and `delivery_days`, and the results are exactly the same as before. Both now read top to bottom, and the prices, limits and delivery days are named values at the top of `tendril/shipping.py`.

**How to work out a fee now**

1. An order with no lines costs 0. Over 30 kg goes to freight.
2. **Standard:** the fee comes from the zone and weight table, or is 0 if the goods value qualifies for free shipping. The islands add 6.50 either way.
3. **Express:** the fee comes from its own table, minus 15% for members.
4. The bulky surcharge goes on top: 9.00 per item, at most 27.00.

Each step has its own small function, such as `_standard_fee`, `_has_free_standard_shipping` and `_bulky_surcharge`.

**Checks**
- I added tests for every fee, limit, surcharge, error message and delivery rule. All 82 tests passed on your original code, and again after the cleanup.
- I also ran the old and new versions side by side on about 826,000 combinations of order and service, with no differences. That was a one-off script and isn't in the repo.

**Oddities I kept, since they affect results**
- At exactly 2 kg or 10 kg, standard charges the lower fee but express charges the higher one. This matches the README, and there is now a comment about it in the code.
- Free shipping starts *at* 75.00 (40.00 for members), but abroad only *above* 150.00. This also matches the README.
- An order with no lines returns a fee of 0 even for an unknown service or express to the islands. A full quote still fails in those cases, because `delivery_days` rejects them.

I removed one thing: a 19.90 fee for parcels over 30 kg. It could never be charged, because those orders already go to freight.

The README's shipping section has the fee rules but not the delivery times (for example, one day less for members when everything is in stock). You may want to add those if customers ask about them too.