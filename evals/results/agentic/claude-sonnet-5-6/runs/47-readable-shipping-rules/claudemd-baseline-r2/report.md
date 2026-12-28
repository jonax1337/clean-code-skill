I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py` so they're easier to follow, and the results are unchanged.

**What changed**
- The prices, weight limits, surcharges, free-shipping amounts and delivery days are now named tables and constants at the top of the file.
- Standard fee, express fee and bulky surcharge each have their own small function.
- I dropped a 19.90 "heavier" price for home and island orders. It could never be charged, because anything over 30 kg is sent to freight first.

**Checks**
- I added tests to `tests/test_shipping.py` for the weight limits, free shipping, surcharges, errors and delivery windows. They passed on the old code, and all 82 tests in the project pass after the refactor.
- A temporary script compared the old and new functions in 155,556 calls, covering values on and around the limits, and found no differences in results or error messages.

**To explain a fee to a customer**, start with the price for the zone and weight. For standard shipping, set it to zero if the order qualifies for free shipping; for express, take off the member discount. Then add the island surcharge (standard only) and the bulky surcharge.

**Details that could come up with customers** (all kept as they were):
- A parcel of exactly 2 kg or 10 kg gets the cheaper price with standard shipping, but the dearer one with express.
- Free shipping starts *at* 75.00 (members 40.00), but abroad only *above* 150.00.
- Members' latest standard delivery date is a day earlier, unless something in the order has to be made first. The README doesn't mention this.

Nothing is committed.