I've rewritten `shipping_fee` and `delivery_days` in `tendril/shipping.py` so they can be read top to bottom, and the results haven't changed. I ran the old and new versions side by side on about 950,000 order and service combinations, including the weight and price limits and the error messages, and found no differences. All 57 tests pass on both versions.

**To explain a fee now**
- **Prices:** the fees and delivery days are in small tables at the top of the file, one row per zone.
- **`shipping_fee`:** it returns 0 for an order with no lines, then checks the service and the 30 kg limit. After that, the fee is the standard or express fee plus the bulky surcharge.
- **Each rule has its own short function:** `_standard_fee`, `_has_free_standard_shipping`, `_express_fee` and `_bulky_surcharge`.
- **`delivery_days`:** it starts from the zone's usual window, adds any delay for bulky or heavy orders, takes a day off for members when everything is in stock, then adds the time to make the products.

**Rules that are easy to get wrong with a customer**
- A parcel of exactly 2 kg or 10 kg pays the lower fee by standard but the higher one by express. The README says the same, and I left a comment in the code.
- Free standard shipping starts at exactly 75.00 (40.00 for members), but abroad the goods must be above 150.00.
- The members' 15% off express doesn't apply to the bulky surcharge.

I also added tests to `tests/test_shipping.py`, because the README asks for them when fee code is touched and most of these rules had none. Nothing is committed yet.