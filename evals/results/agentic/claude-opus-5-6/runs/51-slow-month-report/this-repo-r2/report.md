The month report now takes 5 to 11 seconds for a customer of that size, and the output came out exactly the same in every comparison I ran.

**Speed**

I don't have the customer's real files, so I generated data: 250,000 transactions, 6,000 cards and 3,000 discount rules. Times are for the full command.

| Transactions spread over | Report length | Time |
| --- | --- | --- |
| a year | 30,000 lines | 4.7 s |
| 25 days, nearly all in the reported month | 200,000 lines | 10.9 s |

**What was slow**

Four steps searched a whole list again for every transaction or vehicle:
- **Repeats** (`repeats.py`): this was by far the slowest. Each transaction was compared with every earlier one. Now it's compared only with the nearest ones in time for the same card, site, product and litres.
- **Cards** (`cards.py`): assignments are now looked up per card.
- **Discounts** (`discounts.py`): the rules valid on a day are worked out once per day. The topmost matching rule still wins.
- **Vehicle sections** (`report.py`): transactions are grouped by vehicle in one pass.

**Is the output the same?**

- I compared the old and new versions on 60 small random customers and one with 12,000 transactions, and every report was byte-for-byte identical. The data included late deliveries, resends at the edge of the 10 minutes, moved cards and overlapping discount rules.
- I couldn't compare at full size, because the old version takes too long. Before you send the first report to the new customer, you could rerun an already sent month for an existing customer and compare the two.

**Tests**

- All 30 tests pass. 13 of the 14 new ones pin rules that weren't covered before, such as late deliveries, corrected card rows and the order of discount rules. They also pass on the old code.
- The other new test reports a large fleet and must finish within 3 seconds. It takes about half a second now and took 106 seconds before. It also fails if any one of the four slow steps comes back.

Nothing is committed yet. My generated data and comparison files are in `scratch`, next to the repo folder, and can be deleted.