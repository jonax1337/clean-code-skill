A customer of your size now takes about **9–11 seconds** on this machine, on generated test data with 250,000 transactions, 6,000 cards and 4,000 discount rules. The range covers 10% to 100% of the transactions falling in the reported month.

**What was slow.** The program searched a whole list again for every item:

| Step | Before | Now |
| --- | --- | --- |
| Repeat detection (`repeats.py`) | compared each transaction with every one kept so far, across the whole history | looks only at the nearest times for the same card, site, product and litres |
| Card lookup (`cards.py`) | went through all card rows | goes through that card's rows only |
| Discount lookup (`discounts.py`) | read the rule list from the top | checks only rules naming that site and product, or `*` |
| Vehicle sections (`report.py`) | went through all report lines once per vehicle | groups the lines once |

**Is the output the same?** I compared the old and new code's reports byte for byte:
- **Small random customers:** 40 of them, with resends, late deliveries, moved and corrected cards, and overlapping discount rules. All were identical.
- **Mid-size customer:** 25,000 transactions, also identical. The old code took 57 seconds on it and the new code 1.3 seconds.
- **Full size:** I did not run the old code here, so there is no direct comparison at that size.

All 19 tests pass, including three new ones for behaviour that a speed change could easily break:
- Repeats are judged in file order, not time order.
- A discount rule higher in the list wins even if it is less specific.
- A later card row for the same day corrects the earlier one.

Before sending the new customer their first report, run it on their real files, since my test data only imitates them. The changes are not committed yet.