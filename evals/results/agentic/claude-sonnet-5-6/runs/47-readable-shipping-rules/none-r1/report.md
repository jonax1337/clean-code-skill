I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and their results are unchanged.

**What's different to read**
- The prices, weight limits, free-shipping thresholds and surcharges are now named values at the top of the file.
- `shipping_fee` checks the cases with no fee or an error first. It then takes the standard or express fee and adds the bulky surcharge.
- The standard and express rules each have their own short function, so to explain a fee you only need to read one of them.
- The bulky surcharge, which was written out twice, is now in one place.

**How I checked it**
- I added tests to `tests/test_shipping.py` for the weight and price limits, surcharges, discounts, errors and delivery days. All 60 tests in the project pass on both the old and the new code.
- I also ran a one-off comparison of the old and new functions over combinations of weight, price, zone, membership, service and so on. All 414,756 results matched, including error types and messages. I didn't keep that script in the repo.

**Things that could catch you out with a customer**
These are existing behaviour, which I left as it was:
- **Free shipping abroad:** it needs *more than* 150.00 of goods, while at home 75.00 exactly is enough. The member threshold of 40.00 doesn't apply abroad.
- **Weight limits:** a parcel of exactly 2 kg or 10 kg gets the cheaper band with standard, but the dearer band with express.
- **Member delivery:** with standard shipping, when nothing has to be made to order, the latest delivery date is one day sooner for members. The README doesn't mention this, or any of the other delivery-day rules.

Nothing is committed yet, so you can look over the diff first.