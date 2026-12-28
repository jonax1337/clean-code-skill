I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged. The changes aren't committed.

**How it reads now**
- All prices, limits and surcharges are named at the top of the file.
- `shipping_fee` is the standard or express fee plus the bulky surcharge. Each part has its own short function.
- `delivery_days` is the window for the zone and service, plus production time for made-to-order items.

**Checks**
- I added tests to `tests/test_shipping.py` for the weight and price limits, surcharges, delivery windows and error messages. They passed on the old code before I changed it, and all 72 tests pass on the new code.
- I also ran the old and new versions side by side: 345,636 calls across zones, services, weights, prices and order contents, with 0 differences in results or errors.

**Worth knowing when you explain a fee to a customer** (all existing behaviour, which I kept):
- **Weight limits:** a parcel of exactly 2 kg or 10 kg is in the lower band for standard shipping, but the higher band for express. The README's "up to" and "under" say the same.
- **Member free shipping:** the lower 40.00 limit applies only to home and the islands. Abroad, members need more than 150.00 like everyone else.
- **Delivery for members:** standard orders with nothing made to order get one day less on the latest date. The README doesn't mention this, or any of the other delivery rules.