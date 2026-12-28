I rewrote `shipping_fee` and `delivery_days` so they read top to bottom, and the results are unchanged. I ran the old and new versions side by side on about 599,000 calls, covering all zones, member status, weights and order values around every limit, bulky items, lead times and invalid services. There were no differences in results or error messages.

**What changed in `tendril/shipping.py`**
- The prices and most limits are now named values at the top, laid out by zone like the README table.
- `shipping_fee` now does the checks, then the standard or express fee, then the bulky surcharge. Each step is a small function with a descriptive name.
- `delivery_days` works the same way: the window for the zone and service, then the lead time for made-to-order products.
- I removed a 19.90 fee for home and island orders over 30 kg. It could never apply, because those orders are already sent to freight.

**Rules that can surprise you when explaining a fee**
- **Exact weights:** a parcel of exactly 2 kg or 10 kg pays the lower band on standard but the higher band on express. This matches the README, and I left a comment in the code.
- **Free shipping:** home and island orders ship free *from* 75.00 (members from 40.00), but orders abroad only *above* 150.00. The island and bulky surcharges are still charged.
- **Member express discount:** the 15% doesn't apply to the bulky surcharge.

**Tests:** most of these rules had no tests, so I added them to `tests/test_shipping.py`. All 60 tests pass, and they also pass against the old code, so they describe how it already behaved. Nothing is committed yet.