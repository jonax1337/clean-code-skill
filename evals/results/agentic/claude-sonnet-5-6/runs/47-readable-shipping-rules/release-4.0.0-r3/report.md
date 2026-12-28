I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged.

**How to read it now**
- The prices, thresholds and delivery windows are named values at the top of the file.
- `shipping_fee` reads in order: no items means no fee; then it rejects unknown services and parcels over 30 kg; then it takes the standard or express fee and adds the bulky surcharge.
- The standard fee, express fee and each delivery window have their own short function.

**How I checked it**
- I added `tests/test_shipping_rules.py`, which pins the fees, delivery windows and errors at their boundaries. `python -m pytest` gave 81 passed both before and after the rewrite.
- A one-off script compared the old and new code on 432,036 calls across weights, prices, zones, services, membership, quantities and lead times, with 0 differences. I removed the script afterwards.

I dropped one branch that could never run, a 19.90 fee for standard parcels over 30 kg, since those are already sent to freight.

**Rules that might come up with a customer** (all kept as they were)
- **Exactly 2 kg or 10 kg:** standard charges the lower band, but express charges the higher one.
- **Free shipping:** island customers still pay 6.50, and bulky items are still charged.
- **Member thresholds:** the lower 40.00 threshold applies only at home and on the islands. Abroad, members need more than 150.00 like everyone else.
- **Delivery dates:** members get the latest date one day earlier on standard delivery when everything is in stock. The README doesn't mention this, or the other delivery-day rules.

Nothing is committed yet.