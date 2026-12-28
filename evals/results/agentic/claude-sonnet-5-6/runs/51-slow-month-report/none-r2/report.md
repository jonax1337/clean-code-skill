The month report now takes about 5 seconds on a generated customer of your size (250,000 transactions, 6,000 cards, 4,000 discount rules). Your actual file should be in the same range, but I haven't run it.

**Cause:** the program searched entire lists over and over:

| Step | Before | Now |
| --- | --- | --- |
| Repeat check | compared each transaction with every earlier billed one, across the customer's whole history (probably most of your half hour) | compares only with the same card, site, product and litres |
| Card lookup | read all card rows for each transaction | reads only that card's rows |
| Vehicle sections | went through all the month's lines once per vehicle | groups the lines in one pass |
| Discount lookup | read the rule list from the top each time | checks only rules that could match the site and product, and the first in list order still wins |

**Same output:**
- On 150 random small customers, two months each, the old and new code printed byte-identical reports. The data included resends exactly 10 minutes apart, late deliveries, same-day card corrections and overlapping discount rules.
- They also matched on a mid-size customer with 25,000 transactions, where the old code took 57 seconds and the new one 1.9.
- I didn't run the old code at full size, since it would take far too long.

All 19 tests pass, including three new ones for the ordering rules: same-day card corrections, a general discount rule listed above a specific one, and late-delivered repeats. The changes are uncommitted, so you can review them first.