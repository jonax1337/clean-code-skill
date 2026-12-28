The month report now takes seconds for a customer of your size. On generated data with 250,000 transactions, 6,000 cards and 4,000 discount rules, the full command took:

| Generated data | Time |
| --- | --- |
| History spread over 36 months | 4 s |
| All 250,000 transactions in about one month (a worst case, 237,000 lines of output) | 12 s |

**What was slow:** the program searched whole lists over and over:

- **Repeats:** each transaction was compared with every earlier one in the whole history. This was probably most of your half hour. It now only looks at the nearest times for the same card, site, product and litres (`fuelbook/repeats.py`).
- **Cards and discounts:** every lookup read the full list. Both are now indexed (`cards.py`, `discounts.py`). The first matching discount rule still wins, and for two card rows with the same date the later one still wins.
- **Vehicle sections:** each vehicle went through all the month's lines. The lines are now grouped in one pass (`report.py`).

**Is the output the same?**
- I compared old and new code on 18 random datasets (up to 8,000 transactions), each for two months, and found no differences. The data included resends around the 10-minute limit, late deliveries and repeated card rows.
- On a 40,000-transaction dataset the output was also byte-identical. The old code took 2 min 23 s there, the new code 1.5 s.
- I didn't run the old code at 250,000, and I didn't have your customer's actual file.

All 24 tests pass, including the new ones for the tie and ordering rules and a speed test in `tests/test_scale.py`. That test has a generous 20-second limit, so a slow build machine shouldn't trip it.

The changes are not committed. When you run the new customer's report, check that it finishes as quickly as expected.