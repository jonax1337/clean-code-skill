The month report now takes about 7 seconds for a customer of that size. I measured that on generated data with 250,000 transactions, 6,000 cards and 4,000 discount rules, because I don't have the real customer's file. With all 250,000 transactions falling in the reported month, it took about 8 seconds.

**Cause:** the work grew with the square of the file size. Every transaction was compared with all earlier ones to find repeats. Every reported transaction also went through the whole card list and discount list, and every vehicle went through all report lines.

**Changes** (the rules themselves are the same):
- **`repeats.py`**: a transaction is only compared with the kept ones closest in time for the same card, site, product and litres.
- **`cards.py`**: assignments are stored per card and sorted by date. If two rows have the same date, the one added last still counts.
- **`discounts.py`**: rules are looked up by site and product, including `*`. The first applicable rule in the list still counts.
- **`report.py`**: lines are grouped by vehicle in one pass.

**Is the output the same?** I ran the old and new versions on 26 generated customers, and the reports were byte-for-byte identical:
- 25 were small, with many tricky cases: late deliveries, resends right around the 10-minute limit, corrected card rows and overlapping discount rules.
- One had 12,000 transactions, where the time went from 12.2 to 0.6 seconds.

I didn't compare the two versions at full size, because the old one takes too long. Before the first report goes to the new customer's accounting, you could run an existing customer's month with both versions and compare the files.

All 23 tests pass. Seven are new: six for the rule details that had no test yet, and one that fails if a large fleet takes more than 10 seconds (it currently takes about 1). Nothing is committed yet.