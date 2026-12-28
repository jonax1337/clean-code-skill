The month report now takes under 10 seconds for a customer of that size, and its output matched the old version in every comparison I ran. I don't have the customer's real folder, so I generated one with 250,000 transactions, 6,000 cards and 4,000 discount rules:

| 250,000 transactions | Time |
| --- | --- |
| spread over 12 months | 4.1 s |
| all in the reported month (worst case) | 9.4 s |

**What was slow:** four steps searched a whole list again for every transaction or vehicle.
- **Repeats** (`repeats.py`): each transaction was compared with every earlier one. It's now compared only with the nearest times for the same card, site, product and litres.
- **Discounts** (`discounts.py`): the rule list was read from the top for every transaction. It's now read once per day of the month, and the first rule that applies still wins.
- **Cards** (`cards.py`): each lookup went through all cards; now it only looks at that card's own rows.
- **Vehicle sections** (`report.py`): all lines were scanned once per vehicle; now they are grouped in one pass.

**How I checked the output:**
- **Old against new:** I ran both versions on 60 small random customers and one with 12,000 transactions, and the reports were identical. The data included late deliveries, resends, card corrections and overlapping rules.
- **Not compared at full size:** I didn't run the old version on 250,000 transactions because it would take far too long.
- **Tests:** `python -m pytest` gives 29 passed. I added tests for rules that weren't covered, such as late deliveries, same-day card corrections and rule order. They passed on the old code before I changed anything.

Before the first real send, run last month's report for one or two existing customers and compare it with what they received. For the big customer, just check that the run time is similar on their real file.

Nothing is committed yet.