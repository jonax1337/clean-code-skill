The month report now takes **4.3 seconds** on a made-up customer of your new customer's size: 250,000 transactions, 6,000 cards and 5,000 discount rules. I didn't have their actual file.

**Why it was slow:** four steps searched a whole list again for every item. Each now looks only at the entries that can matter:

| Step | Before | Now |
| --- | --- | --- |
| Finding resent transactions (`repeats.py`) | compared each one with all billed before it | compares only with the same card, site, product and litres |
| Finding a card's vehicle (`cards.py`) | read every card row | reads that card's rows |
| Finding the discount (`discounts.py`) | read the rule list from the top | checks only rules for that site and product or `*`; the earliest in your list still wins |
| Building vehicle sections (`report.py`) | went through all lines once per vehicle | groups the lines in one pass |

**Is the output the same?**
- **Old against new:** the printed reports were byte-for-byte identical on 40 small generated customers, packed with resends, late deliveries, moved cards and overlapping rules.
- **Larger case:** they were also identical with 30,000 transactions, where the old code took 82 s and the new code 1.3 s.
- **Full size:** I ran only the new code, so there is no old report to compare with at that size.
- **Tests:** I added 8 test cases for the ordering rules, such as which of two late-delivered copies gets billed. They passed on the old code, and all 24 tests pass on the new code.

Run it once on the customer's real folder before the report goes to their accounting, mainly to confirm the run time. The changes are not committed yet.