I've rewritten `shipping_fee` and `delivery_days` in `tendril/shipping.py` so they read top to bottom, and the results haven't changed.

**What it looks like now**
- **Tables at the top:** fees and delivery days are listed by zone. Every limit and surcharge has a name, such as `FREE_SHIPPING_FROM_CENTS` or `MAX_BULKY_SURCHARGE_CENTS`.
- **`shipping_fee`:** it checks the order, takes the standard or express fee, then adds the bulky surcharge. Each of those steps, and the free-shipping rule, has its own short function.
- **`delivery_days`:** it looks up the zone's window, adds any delays, then adds the longest lead time.
- **Removed:** a 19.90 fee for home and island parcels over 30 kg. It could never be charged, because those orders go to freight first.

**How I checked it**
- The existing tests covered little of this, so I added cases for every fee, limit, surcharge and error message. They passed on the old code before I changed anything, and all 98 tests in the project pass now.
- I also ran the old and new versions side by side on 494,208 combinations of order and service, including nonsense input. There were no differences in results or error messages. That script was temporary and isn't in the repo.

**Oddities I kept, which could matter when you explain a fee**
- **Exact weights:** a parcel of exactly 2 kg or 10 kg pays the lower fee on standard but the higher one on express. The README says the same.
- **Free shipping:** in the UK it starts at exactly 75.00 (members 40.00), but abroad the goods must be above 150.00.
- **Orders with no items:** the fee is 0 even for an unknown service or express to the islands, though `delivery_days` still rejects both.
- **Delivery rules missing from the README:** on standard, bulky items or more than 20 kg add one day to the latest date, or two abroad. Members get standard a day sooner only if everything is in stock. I left the README alone, but these would be worth adding.