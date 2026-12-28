The report now takes about 10 seconds or less for a customer of that size. I tested with generated files of 250,000 transactions, 6,000 cards and 4,000 discount rules:

| Test data | Run time |
|---|---|
| Transactions spread over 36 months | about 4 s |
| All 250,000 in the reported month (worst case) | about 9–10 s |

**Cause:** four steps each searched a whole list again for every item.

| Step | Before, each time searched | Now searches |
|---|---|---|
| Repeat check (`repeats.py`) | every transaction kept so far | the nearest kept times for the same card, site, product and litres |
| Card lookup (`cards.py`) | all card rows | that card's rows |
| Discount lookup (`discounts.py`) | the rule list from the top | only rules that can match the site and product; the one highest in the list still wins |
| Vehicle sections (`report.py`) | all report lines, once per vehicle | lines grouped by vehicle in one pass |

**Same output:** the old and new code produced byte-identical reports on four generated customers, with up to 30,000 transactions and including resends and late deliveries. I didn't run the old code at full size, so there is no full-size comparison. Before relying on it, you could compare one real report from an existing customer against the one the old version produced.

**Tests:** I added tests for the ordering rules a faster version could easily break: which of two resends is billed, which card row wins and which discount rule wins. They passed on the old code, and all 37 tests pass now. I didn't add a timing test.

The changes are not committed.