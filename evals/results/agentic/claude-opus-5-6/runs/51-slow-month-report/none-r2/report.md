The month report for a customer of that size now takes about 7 seconds instead of running for over half an hour. I measured that on generated data with 250,000 transactions over a year, 6,000 cards and 4,000 discount rules. With all 250,000 transactions packed into about one month it took 16 seconds.

**What was slow:** four steps searched a whole list again for every item, so the time grew with the square of the customer's size.

| Step | Before | Now |
| --- | --- | --- |
| Repeats (`repeats.py`) | compared with every earlier transaction | compared only with the nearest times for the same card, site, product and litres |
| Vehicle of a card (`cards.py`) | searched all card rows | looks only at that card's own rows, sorted by date |
| Discounts (`discounts.py`) | read the list from the top each time | finds the first valid rule per site and product once per day, and the topmost one still wins |
| Vehicle sections (`report.py`) | went through all lines for each vehicle | groups the lines once |

**Is the output the same?** I ran the old and new versions on 41 generated customers and the reports were byte for byte identical. The data included late deliveries, chains of resends, card corrections for the same day, overlapping discount rules, and litres written as `40.0` and `40.00`. The largest of these had 12,000 transactions, because the old version is too slow to compare at full size.

All 20 tests pass. Four of them are new and cover rules that weren't tested before:
- The last correction for a day counts.
- The first discount rule wins, even over a more specific one further down.
- A repeat doesn't extend the 10-minute window.
- The transaction delivered first is the one that is kept.

These four also pass on the old code, so they describe how it already behaved.

I didn't have the real customer's files. Before their first report goes out, you could rerun a month you've already sent to another customer and compare the two. Nothing is committed yet.