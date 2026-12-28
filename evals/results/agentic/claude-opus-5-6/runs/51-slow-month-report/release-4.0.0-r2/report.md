The month report now takes about 6 to 11 seconds for a customer of that size, and its output matched the old code in every comparison I ran. I don't have the customer's real files, so I measured on generated data with 250,000 transactions, 6,000 cards and 4,000 discount rules:

| Transactions spread over | Time |
| --- | --- |
| 400 days (about a month's share in the report) | 5.6 s |
| 28 days (nearly all in the report) | 10.8 s |

**What was slow:** four steps searched a whole list again for every transaction or vehicle. Each one now looks only at the entries that can matter:
- **Repeats** (`repeats.py`): each transaction is compared only with the nearest times of the same card, site, product and litres, not with every earlier transaction.
- **Cards** (`cards.py`): only that card's own rows are searched.
- **Discounts** (`discounts.py`): only rules for that site and product, or `*`, are searched. The topmost rule that applies still wins, even if it is a general one.
- **Vehicle sections** (`report.py`): lines are grouped by vehicle in one pass.

**How I checked that the output is the same:**
- **Old against new:** I compared the printed reports of both versions on 40 random small customers, two months each, plus one with 10,000 transactions. All 81 were byte-identical. The data was full of late deliveries, resends, card corrections, and overlapping or expired rules.
- **Full size:** I did not run the old code at 250,000 transactions, because it would take far too long. That size is only timed, not compared.
- **Tests:** `python -m pytest` gives 27 passed. Of these, 11 are new and cover order-dependent rules the existing tests left open. They also passed on the old code before I changed anything.

There is no speed test in the suite, since those tend to fail at random on busy machines. Before the first real run, you could compare a report you already sent to another customer with the new output. Nothing is committed yet.