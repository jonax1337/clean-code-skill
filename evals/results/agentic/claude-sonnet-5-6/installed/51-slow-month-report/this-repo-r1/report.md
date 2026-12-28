The month report now takes **about 4 to 8 seconds** on made-up data of your customer's size: 250,000 transactions, 6,000 cards and 3,000 discount rules. I didn't have their actual files.

| Test data | Time | Report length |
| --- | --- | --- |
| Mostly older history, about 10% in the reported month | 3.8 s | 40,000 lines |
| All 250,000 transactions in the reported month | 7.7 s | 256,000 lines |

**Cause:** four steps searched a whole list again for every item. Each now looks only at the entries that can matter:

| Step | Before | Now |
| --- | --- | --- |
| Finding resent transactions (`repeats.py`) | compared with every earlier billed transaction | only the nearest in time with the same card, site, product and litres |
| Finding a card's vehicle (`cards.py`) | read all card rows | only that card's rows |
| Finding the discount (`discounts.py`) | read the rule list from the top | only rules for that site and product, including the `*` ones; the earliest in your list still wins |
| Building vehicle sections (`report.py`) | read all lines once per vehicle | groups the lines in one pass |

**Is the output the same?**
- I ran the old and new code on six generated customers (3,000 to 12,000 transactions, with resends, late deliveries, card moves and overlapping rules). The reports were byte-for-byte identical.
- I didn't run the old code at full size, so the comparison only covers those smaller sets.
- I added tests for the ordering rules a faster version could easily break, such as which of two resends is billed and which card row or discount rule wins. They passed on the old code, and all 23 tests pass on the new code.

Before the big customer's report goes to their accounting, I'd run one of your existing customers' months through both the old and new version and compare the two files. That checks it against real data as well. The changes are not committed.