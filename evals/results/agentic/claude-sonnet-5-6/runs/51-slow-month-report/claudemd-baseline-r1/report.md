The month report now takes about **6–7 seconds** for a customer of your size. I measured that on this machine with made-up data: 250,000 transactions, 6,000 cards and 4,000 discount rules. I didn't have the customer's actual files, so their time may differ somewhat.

**Why it was slow:** each step searched an entire list every time. The biggest cost was almost certainly repeat detection, which compared every transaction with all those kept before it, billions of comparisons at your size.

**What changed:**
- **Repeats** (`repeats.py`): a transaction is only compared with the nearest earlier and later ones of the same card, site, product and litres.
- **Cards** (`cards.py`): a lookup only reads that card's rows.
- **Discounts** (`discounts.py`): only rules for that site and product, including the `*` ones, are checked. The first one in your list still wins.
- **Vehicle sections** (`report.py`): the report lines are grouped by vehicle once, instead of being filtered again for every vehicle.

**Is the output the same?**
- The old and new code gave byte-identical reports for 60 random customers (1,500 transactions each) and one with 20,000. The data included late deliveries, resends around the 10-minute limit, card corrections and overlapping discount rules.
- On the 20,000-transaction customer, the old code took 38 s and the new one 3.6 s.
- I couldn't compare at full size, because the old code is too slow to finish there.

**Tests:** all 24 pass. The new ones cover late deliveries, repeats, same-day card corrections and discount rule order. `tests/test_scale.py` requires a 30,000-transaction report to finish within 10 seconds; the old code fails it.

The changes are not committed. Before you send this customer's first report, I'd run it once on their real folder to check the time.