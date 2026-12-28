The month report now takes about 5 seconds for a customer of that size, and the output was identical in every comparison I ran. I didn't have the customer's real files, so I measured with generated data.

## Cause
For every transaction, the program searched all earlier transactions, all cards and the whole discount list. For every vehicle, it then went through all the lines of the month again. It now looks only at the entries that can match:

- **Repeats** (`repeats.py`): compared only with kept transactions that have the same card, site, product and litres.
- **Cards** (`cards.py`): only that card's own rows are checked.
- **Discounts** (`discounts.py`): only rules for that site and product, including the `*` rules, are checked. The topmost valid rule in the list still wins.
- **Vehicle sections** (`report.py`): lines are grouped by vehicle once.

## Timing
All runs with 250,000 transactions used 6,000 cards and 3,000 discount rules:

| Data | Before | Now |
| --- | --- | --- |
| 250,000 transactions over two years, one month reported | not run | 5 s |
| 250,000 transactions, all in the reported month | not run | 10.5 s |
| Same, with all rules on only 3 sites | not run | 10 s |
| 20,000 transactions, all in the reported month | 39 s | about 1 s |

## Is the output the same?
- **Old against new:** I compared the printed reports for 25 random small customers, two months each, plus the 20,000-transaction one. All 51 were identical. The data included late deliveries, resends around the 10-minute limit, card corrections and overlapping discount rules.
- **Tests:** I added 10 tests for rules that weren't covered, such as a correction for the same day or a general discount above a specific one. They passed on the old code first, and all 26 tests pass now. Breaking the new code on purpose in six places made tests fail each time.
- **Not covered:** the full-size reports have no old version to compare with, because the old code takes too long. There is also no automatic speed test, since those tend to fail at random on slow machines.

Before the first report goes out to the new customer, run last month's report for one or two existing customers and compare it with what you sent them. Nothing is committed yet.