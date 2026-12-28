The report for a customer that size now takes about 5 to 8 seconds. I measured that on generated data with 250,000 transactions, 6,000 cards and 4,000 discount rules, because I don't have the real customer's files. The 8 seconds is the case where all 250,000 transactions fall within about a month.

**Cause:** four steps went through a whole list again for every item. The rules themselves haven't changed, only how the data is looked up:
- **Repeats** (`repeats.py`): each transaction was compared with every earlier one that was kept. Now it is only compared with the nearest times for the same card, site, product and litres.
- **Cards** (`cards.py`): assignments are now stored per card and sorted by date. For the same day, the row added last still wins.
- **Discounts** (`discounts.py`): the rules in force are now worked out once per day. The first matching rule in the list still counts.
- **Vehicle sections** (`report.py`): lines are grouped by vehicle once, instead of searching all lines for each vehicle.

**Is the output the same?** I ran the old and new versions side by side, and the output was byte-for-byte identical every time:
- 40 random small customers, with late deliveries, chains of resends, card corrections and overlapping discount rules.
- One mid-sized customer with 12,000 transactions, which went from 9.9 to 1.0 seconds.

I didn't compare at full size, because the old version takes too long there. Before the first big report goes out, you could re-run a month you've already sent to another customer and compare the two files.

**Tests:** all 25 pass, 9 of them new. Eight cover rules that had no test yet, such as same-day card corrections and resends arriving out of order. The ninth runs a large fleet with a 10-second limit; the old code was still running when I stopped it after 25 seconds.

Nothing is committed yet.