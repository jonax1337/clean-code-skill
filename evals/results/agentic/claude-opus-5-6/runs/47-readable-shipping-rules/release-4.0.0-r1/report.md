I've rewritten `shipping_fee` and `delivery_days` so they read from top to bottom, and the results haven't changed. I ran the old and new versions side by side on 277,236 calls, covering every zone, both services, members and non-members, and values around the weight and price limits. Every fee, delivery window and error message was identical. `python -m pytest` gives 91 passed.

**What's different in `tendril/shipping.py`**
- All prices, limits, surcharges and delivery times are now in named tables and constants at the top, laid out much like the README table.
- `shipping_fee` now shows the calculation in order: the standard or express fee, then the bulky surcharge. Each rule has its own small function, such as `_ships_free` or `_bulky_surcharge`.
- `delivery_days` works the same way: the base days for the zone, extra days for bulky or heavy orders, then the time to make any item that isn't in stock.
- I removed a 19.90 fee that could never be charged, because orders over 30 kg are rejected before that point.

**Tests:** the existing ones covered few of the rules, so I added tests for the rest to `tests/test_shipping.py`. They passed on the old code before I changed anything.

**Oddities I kept, which may help when explaining a fee**
- **Exact weights:** a parcel of exactly 2 kg or 10 kg pays the lower fee for standard but the higher one for express. The README says this too.
- **Free shipping:** at home and on the islands it starts at exactly 75.00 (40.00 for members). Abroad, the goods must be above 150.00.
- **Member delivery:** members' latest standard delivery date is one day earlier, but only if everything is in stock. The README doesn't mention this, or the extra days for bulky orders and standard orders over 20 kg.
- **Empty orders:** an order with no items has a fee of 0, even if the service name is invalid.
- **Negative quantities:** nothing rejects these when orders are read in. A negative bulky quantity doesn't lower the surcharge, as before.

Nothing is committed yet.