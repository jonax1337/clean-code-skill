The report should now finish in seconds for a customer that size. I don't have their real files, so I timed it on generated data: 250,000 transactions, 6,000 cards and 4,000 discount rules.

| Case | Time |
| --- | --- |
| Transactions spread over two years | about 5 s |
| All 250,000 transactions in the reported month | about 11 s |

I didn't time the old code at full size. On a smaller file of 12,000 transactions, it went from 14.4 s to 1.0 s.

**The cause:** four steps searched a whole list again for every item, so the time grew with the square of the file size. The rules themselves haven't changed:
- **Repeats** (`repeats.py`): a transaction is only compared with earlier ones that have the same card, site, product and litres, not with every transaction since the customer joined.
- **Cards** (`cards.py`): only that card's own rows are checked.
- **Discounts** (`discounts.py`): rules are grouped by site and product, including the `*` rules. The topmost rule that applies still wins.
- **Vehicle sections** (`report.py`): lines are sorted into vehicles in one pass.

**Is the output the same?** I compared complete reports from the old and new code for 81 generated customers, and all were identical. They included late deliveries, chains of repeats, card corrections and overlapping discount rules. The full-size reports have no old version to compare against.

**Tests:** `python -m pytest` gives 40 passed, up from 16. The new tests cover order-dependent rules such as late deliveries, corrections for the same day and which discount rule wins. I ran them on the old code first, and they passed there too.

Before the first report goes to the new customer's accounting, rerun a month you've already sent to another customer and compare the two files. Nothing is committed yet.