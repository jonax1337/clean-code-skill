The month report now takes about 4–5 seconds on a generated customer of your size (250,000 transactions, 6,000 cards, 4,000 discount rules). I didn't have the real customer's file, so try it on that before relying on the timing.

**Cause:** the program searched whole lists over and over. The worst case was repeat detection, which compared each transaction with every earlier one in the whole history.

**Changes:**
- **Repeats** (`repeats.py`): a transaction is compared only with the nearest earlier and later kept ones with the same card, site, product and litres.
- **Cards** (`cards.py`): only that card's assignment rows are searched.
- **Discounts** (`discounts.py`): only rules naming that site and product, or `*`, are checked. The first applicable rule in list order still wins.
- **Vehicle sections** (`report.py`): the lines are grouped by vehicle once, not filtered again for every vehicle.

**Same output:** old and new code produced byte-identical reports for February and March on three generated customers, the largest with 30,000 transactions, 6,000 cards and 3,000 rules. These included resends, out-of-order deliveries, moved cards and overlapping discount rules. I didn't compare at 250,000, where I only ran the new code.

**Tests:** all 23 pass. The new ones cover the rules the speed-up could have broken, such as chains of resends, late deliveries, rule order and same-day card corrections. `tests/test_performance.py` is a speed test with a 15-second limit: it fails on the old code (the run took about 90 seconds) and passes on the new. Since it depends on timing, it could fail on a very slow machine.

To check the real file, run `python -m fuelbook.cli <customer folder> 2026-11` with their folder and the month you need. Nothing is committed yet.