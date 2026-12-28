I've rewritten `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged. All 65 tests pass, and a side-by-side run of the old and new code gave 196,596 identical results, including error types and messages, across zones, services, weight and price boundaries, membership and bulky items.

**How it reads now**
- Fees, thresholds, surcharges and delivery days are named values at the top of the file, so you can look up a number without tracing any branches.
- `shipping_fee` handles the cases with no fee to calculate, then hands over to a standard or express calculation. Each goes in order: weight fee, then free shipping or member discount, then surcharges.
- `delivery_days` starts from the zone's usual window and then applies the adjustments.

I also added tests to `tests/test_shipping.py`, as the README asks. They passed on the old code before I changed anything.

**For explaining charges to customers**
The "Shipping" table in `README.md` is the quickest reference for fees, and I saw nothing there that contradicts the code. It doesn't cover delivery dates, and one rule there is easy to miss: **members' standard delivery has a latest date one day earlier**, as long as nothing in the order has to be made first. For example, a small home order shows 1–2 working days for a member and 1–3 for everyone else. Express isn't affected.

Nothing is committed, so you can review the diff first.