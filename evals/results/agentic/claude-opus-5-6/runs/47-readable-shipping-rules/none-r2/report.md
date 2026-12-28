I've rewritten `shipping_fee` and `delivery_days` in `tendril/shipping.py` so they're readable, and the results haven't changed. I ran the old and new versions side by side on about 726,000 combinations of order and service, including the exact weight and price limits and the error messages, and found no differences. All 60 tests pass. Nothing is committed yet.

**How it reads now**
- All fees, limits and surcharges are named at the top of the file, with fees listed by zone for light, medium and heavy parcels.
- `shipping_fee` now follows the order you'd explain it in: check the service, check the 30 kg limit, take the standard or express fee, then add the bulky surcharge.
- `delivery_days` takes the window for the zone and service, then adds the time needed to make the slowest product.
- Each rule has its own short function, such as `_ships_free` or `_bulky_surcharge`.
- I dropped a 19.90 fee from the old code that could never be charged, because orders that heavy already go by freight.

**Tests:** only five tests covered these functions, and the README asks for more when fee code is touched. I added tests for the rest of the rules, and they pass on the old code too.

**Rules that could trip you up with a customer**
- **Exact weights:** a parcel of exactly 2 kg or 10 kg pays the lower fee with standard but the higher one with express. The README says the same.
- **Free shipping:** in the UK it starts at exactly 75.00 (40.00 for members), but abroad the goods must be over 150.00.
- **Delivery times:** the README doesn't explain what changes them:
  - Bulky items add time to both services.
  - Parcels over 20 kg add time to standard only.
  - Members get a latest date one day earlier on standard, if everything is in stock.