I've rewritten `shipping_fee` and `delivery_days` so they can be read top to bottom, and the results are unchanged. I ran the old and new code side by side on about 262,000 generated cases, and there were no differences in fees, delivery days or error messages. The cases covered every zone, members and non-members, the weight and price limits, and bulky and made-to-order items. `python -m pytest` gives 97 passed.

**How to read it now**
- All prices, limits and day counts are named at the top of `tendril/shipping.py`, with the fee tables laid out like the ones in the README.
- **`shipping_fee`**: it takes the standard or express fee and adds the bulky surcharge. The free-shipping rules are on their own in `_ships_free`.
- **`delivery_days`**: it takes the zone's delivery window, adjusts it for bulky or heavy orders and for members, then adds the longest lead time.
- I removed a 19.90 fee for parcels over 30 kg. It could never be charged, because those orders already go to freight.

The README asks for tests on code that decides fees, so I added them to `tests/test_shipping.py`. They passed on the old code before I changed anything.

**Rules that may surprise a customer** (I kept them all as they were)
- A parcel of exactly 2 kg or 10 kg gets the cheaper fee with standard, but the higher one with express. The README says this too.
- "Free" standard shipping still includes the island and bulky surcharges.
- Members' standard delivery window ends one day earlier, but only if everything is in stock. The README doesn't mention this, or any other delivery-day rule.
- An order with no items costs 0 to ship, even with an unknown service or express to the islands. `delivery_days` rejects both of those.

Nothing is committed yet.