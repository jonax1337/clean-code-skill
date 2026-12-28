The report is now fast enough for that customer. On generated data of your size (250,000 transactions, 6,000 cards, 4,000 discount rules) it took **about 7 seconds** with two years of history. With all 250,000 transactions in the reported month, an extreme case, it took about 13 seconds. I didn't have the customer's real file, so expect their time to differ somewhat.

**What was slow** was repeated searching through whole lists:

| Step | Before | Now |
|---|---|---|
| Repeat detection (`repeats.py`) | compared each transaction with every earlier one kept | compares only with the closest in time for the same card, site, product and litres |
| Card lookup (`cards.py`) | searched all card rows | searches only that card's rows |
| Discount lookup (`discounts.py`) | read the rule list from the top | looks only at rules that can match the site and product; the topmost valid one still wins |
| Vehicle sections (`report.py`) | went through all lines once per vehicle | groups the lines once |

**Is the output the same?**
- **Old against new:** I compared the output on 40 small random customers full of resends, overlapping rules and reassigned cards, and on one mid-size customer (30,000 transactions). All were byte-identical. On the mid-size one, the time went from 76 s to 1.9 s.
- **Not compared at full size:** the old code is too slow for that.
- **Tests:** I added tests for late deliveries, chains of resends, card corrections and which discount rule wins. They passed on the old code before I changed anything, and `python -m pytest` now gives 33 passed.

The changes are not committed. For an extra check before reports go to accounting, run a mid-size real customer with both the old and new version and compare the two files.