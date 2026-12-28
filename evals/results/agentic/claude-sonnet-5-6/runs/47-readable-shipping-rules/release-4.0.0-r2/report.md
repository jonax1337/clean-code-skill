I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged.

**To explain a fee to a customer, read it in this order:**
1. An empty order costs nothing. Over 30 kg goes to freight, so there's no automatic fee.
2. Take the base fee for the zone and weight from the `STANDARD_FEES` or `EXPRESS_FEES` table.
3. For standard, `_ships_free` decides whether the base fee drops to zero, then the islands add 6.50. For express, members get 15% off.
4. Add the bulky surcharge: 9.00 per item, at most 27.00.

The delivery window works the same way: days for the zone, then extra days for bulky or heavy parcels, then production time.

**Checks**
- Before the rewrite, I added boundary tests to `tests/test_shipping.py` and ran them against the old code. `python -m pytest` gave 83 passed both before and after.
- I also ran the old and new versions side by side on generated orders: 374,418 comparisons of results and error messages, all identical. That was a throwaway script, so it isn't in the repo.

**One thing removed:** the old code had a 19.90 standard fee for parcels over 30 kg. It could never apply, because those orders are sent to freight first.

**Things that may come up with customers**
- **Exactly 2 kg or 10 kg:** standard charges the lower band, but express charges the higher one. The README table says the same, and I added a comment in the code.
- **Members' delivery dates:** on standard delivery, members with everything in stock get a latest date one working day earlier. I didn't find this in the README, so check that it's intended before quoting it to anyone.
- **Members ordering from abroad:** they don't get the 40.00 free-shipping threshold. Like everyone abroad, they need more than 150.00 of goods after discount, which matches the README.

Nothing is committed yet.