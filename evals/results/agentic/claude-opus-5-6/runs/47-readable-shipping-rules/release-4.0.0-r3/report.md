I've rewritten `shipping_fee` and `delivery_days` so they can be read from top to bottom, and the results are unchanged. I ran the old and new versions side by side on 434,844 generated comparisons, covering the limits for weight, price, zone, membership, bulky items and lead time. There were no differences, error messages included. `python -m pytest` gives 87 passed.

**What changed in `tendril/shipping.py`**
- **Prices and limits:** all fees, thresholds, surcharges and delivery windows are now named values at the top of the file, laid out much like the README table.
- **`shipping_fee`:** it now handles the special cases first (no lines, unknown service, over 30 kg). Then it adds the standard or express fee to the bulky surcharge, with a small named function for each.
- **`delivery_days`:** it takes the normal window for the zone and service, then adds the longest lead time.

**Explaining a fee to a customer**
1. Look up the base fee by zone and weight.
2. For standard, check whether the order ships free. For express, take off the 15% member discount.
3. Add 6.50 for the islands.
4. Add 9.00 per bulky item, up to 27.00.

**Tests:** the existing ones covered only a few cases, so I added more in `tests/test_shipping.py`. They passed on the old code before I changed anything.

**Quirks I kept**
- A parcel of exactly 2 kg or 10 kg pays the lower fee for standard but the higher one for express. The README says the same ("up to" and "under").
- Members get a latest delivery date one working day earlier on standard orders, but only if nothing in the order has a lead time. The README doesn't mention this.
- An order with no lines costs 0, even if the service name is invalid.
- Negative quantities aren't rejected anywhere. A negative bulky count simply adds no surcharge, and a comment in the code says so.

Nothing is committed yet.