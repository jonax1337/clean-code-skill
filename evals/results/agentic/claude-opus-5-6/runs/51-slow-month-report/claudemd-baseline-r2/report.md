The month report now takes about 6 seconds for a customer of that size. I measured this with made-up data: 250,000 transactions over a year, 6,000 cards and 4,000 discount rules. With all 250,000 transactions in a single month, it took about 12 seconds.

**Cause:** four steps searched a whole list again for every transaction or vehicle, so the time exploded as customers grew. Each step now looks up only the entries that matter:
- **Repeats** (`repeats.py`): compares a transaction only with the nearest earlier-kept ones for the same card, site, product and litres.
- **Cards** (`cards.py`): looks only at that card's own rows.
- **Discounts** (`discounts.py`): looks only at rules for that site and product, including the `*` rules. The topmost valid rule still counts.
- **Vehicle sections** (`report.py`): groups the lines once instead of searching all of them for each vehicle.

**Same output:** I ran the old and new versions on 40 random customers and one medium one with 12,000 transactions, and every report was byte-for-byte identical. The data included late deliveries, resends right at the 10-minute limit, card corrections and overlapping discount rules.

I didn't compare the two versions at full size, because the old one is too slow there. I also don't have the real customer's file. Before the first report goes out, you could rerun a past month for an existing customer and compare it with the one you sent.

**Tests:** all 24 pass, 8 of them new. Seven cover rules that weren't tested before, such as corrections for the same day, late deliveries and a general discount above a specific one. The eighth reports a large customer with a 5-second limit, and the old code fails it.

Nothing is committed yet.