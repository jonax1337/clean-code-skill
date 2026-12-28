The month report now takes about 6 seconds for a customer of that size, and the output is unchanged in every comparison I ran. I didn't have the customer's real files, so I timed it on generated data: 250,000 transactions over a year, 6,000 cards and 4,000 discount rules. With all 250,000 transactions in a single month it takes about 12 seconds.

**What was slow:** four steps searched a whole list again for every item.

| File | Before | Now |
| --- | --- | --- |
| `repeats.py` | compared each transaction with every earlier one kept | looks only at the nearest times for the same card, site, product and litres |
| `cards.py` | went through all card rows per transaction | looks only at that card's rows |
| `discounts.py` | read the discount list from the top per transaction | looks only at rules that fit the site and product; the topmost valid rule still wins |
| `report.py` | went through all lines once per vehicle | groups the lines by vehicle once |

**Checking the output:** I ran the old and new versions side by side, and the reports were byte-for-byte identical each time:
- **Small customers:** 60 random ones, built to hit the tricky cases: late deliveries, chains of resends, corrected card rows and overlapping discount rules.
- **Medium customer:** one with 8,000 transactions.

I didn't compare the two versions at full size, because the old one takes too long there. Before the first report goes to the new customer's accounting, you could compare one old and one new report for an existing large fleet.

I also added five tests for rules that weren't covered before, such as a corrected card row on the same day and a general discount above a specific one. They pass on the old code too, so they describe the existing behaviour. All 21 tests pass, and nothing is committed yet.