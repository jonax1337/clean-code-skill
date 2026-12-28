I rewrote `shipping_fee` and `delivery_days` in `tendril/shipping.py`, and the results are unchanged. The fees and thresholds are now named constants at the top, and each rule has its own short function. `shipping_fee` now reads in this order:

1. An order with no lines costs nothing.
2. An unknown service is refused.
3. Over 30 kg goes to freight.
4. Otherwise it charges the standard or express fee, plus the bulky surcharge.

**Checks**
- I added `tests/test_shipping_rules.py`, which covers the rules at their boundaries. It passed on the old code before I changed anything.
- `python -m pytest` on the new code: 83 passed.
- I also ran the old and new versions side by side on generated orders: 2,150,400 comparisons of results and error messages, 0 differences.

**Worth knowing when you explain a fee**
- **Free standard shipping abroad:** it starts only *above* 150.00 of goods after discount, for members too. The 75.00 and 40.00 thresholds apply only to home and the islands. The README sentence can be read as if 75.00 applied abroad as well.
- **Weight limits:** at exactly 2 kg or 10 kg, standard charges the lower band but express charges the higher one. The README's wording agrees.
- **Delivery days:** the README doesn't describe these rules. One easy to miss: a member's latest date for standard delivery is one day sooner when nothing has to be made first.

**Small differences in the code itself**
- The old 19.90 standard rate is gone. It applied only above 30 kg, and those orders are refused as freight before reaching it.
- A negative bulky quantity still adds no surcharge, as before. Nothing I read rejects negative quantities when orders are loaded, so you may want to add that check separately.

Nothing is committed.