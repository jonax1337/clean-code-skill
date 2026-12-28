I've rewritten `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged. I ran the old and new versions side by side on about 220,000 combinations and found no differences. They covered zone, member or not, weights and prices around every limit, discounts, bulky items, lead times and service. All 70 tests pass.

**What's different to read**
- The fees and delivery windows are now tables at the top of the file, laid out like the ones in the README.
- `shipping_fee` now reads in the order you'd explain it to a customer:
  1. Check the service and whether the order needs freight.
  2. Work out the standard or express fee.
  3. Add the bulky surcharge.
- Each rule has its own small function: `_standard_fee`, `_ships_free`, `_express_fee` and `_bulky_surcharge`.
- `delivery_days` starts from the table, then adjusts for bulky or heavy orders, membership and lead time.

**Tests:** the old ones covered only a few cases, so I added 54 to `tests/test_shipping.py`. They passed on the old code before I changed anything.

**Quirks I kept that may come up with customers**
- A parcel of exactly 2 kg or 10 kg pays the lower fee with standard shipping, but the higher one with express.
- Free shipping starts at exactly 75.00 (40.00 for members), but abroad it has to be over 150.00.
- The README doesn't mention some delivery rules. Standard orders that are bulky or over 20 kg get a later latest date: 1 day, or 2 abroad. Bulky express orders take 1 day longer. Members' latest date is 1 day sooner on standard orders if everything is in stock.

Nothing is committed yet.