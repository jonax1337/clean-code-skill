The report is now fast enough for that size: on made-up data matching your numbers, it took about 6 to 11 seconds.

**Cause:** four steps searched a whole list for every item:
- The repeat check compared each transaction with all billed ones before it, across the whole history. With 250,000 transactions that is up to about 31 billion comparisons.
- Each vehicle lookup read the whole card list.
- Each discount lookup read the rule list from the top.
- Each vehicle section read through all of the month's lines.

Each of these now looks only at entries for the same purchase, card, site and product, or vehicle. The billing rules are unchanged, including "first rule in the list wins" and repeats being judged in the order the terminals delivered them.

**Timings** (250,000 transactions, 6,000 cards, 5,000 rules, 300 sites):

| Data | Time |
| --- | --- |
| Transactions spread over two years | about 6 s |
| All 250,000 in the reported month (a 250,000-line report) | about 11 s |
| 20,000 transactions, 600 cards, 2,000 rules: before → after | 32 s → 1.7 s |

**Same output:** old and new code produced byte-identical reports in all 42 comparisons (21 random data sets, two months each, up to 20,000 transactions). The old code is too slow to compare at full size.

**Tests:** I added tests for the order-dependent cases, such as chains of repeats, late deliveries, card corrections and overlapping discount rules. They passed on the old code, and all 25 tests pass on the new code.

**One limit:** I assumed your discount rules are spread over many sites and products. If thousands of them share the same site and product entry (for example `*,*` with different date ranges), discount lookup would still be slow. I didn't time that case. If the new customer's run is still slow, check `discounts.csv` for this first.

I haven't run their actual file, and nothing is committed.