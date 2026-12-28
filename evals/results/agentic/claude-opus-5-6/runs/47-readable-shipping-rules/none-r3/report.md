I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py` so they read top to bottom, and the results are unchanged. I ran the old and new versions side by side on about 60,000 made-up orders, with standard, express and an invalid service. That was 362,916 comparisons with no differences, including error messages. The weights and prices sat right at and around the limits.

**What's different**
- **Named values:** all fees, limits and delivery days now sit in tables and named values at the top of the file.
- **Fees:** `shipping_fee` rules out orders it can't price, works out the standard or express fee, then adds the bulky surcharge. Each of those is a short function of its own.
- **Delivery:** `delivery_days` starts from the normal window for the zone, adjusts it for bulky, heavy or member orders, then adds the time needed to make the products.
- **Dead code:** I removed a 19.90 fee that could never be charged, because orders over 30 kg are already sent to freight.

**Tests:** the README asks for tests on fee and delivery code, and most of these rules had none, so I added them to `tests/test_shipping.py`. They passed on the old code before I changed anything, and all 68 tests in the project pass on the new code.

**When you next explain a fee:** a parcel of exactly 2 kg or 10 kg gets the lower fee with standard shipping but the higher one with express. The README says the same ("up to" and "under"), so I kept it and added a comment in the code.

Nothing is committed yet.