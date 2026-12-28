The report is now fast enough for that customer. On generated data of your size it takes about 5 to 10 seconds.

**Cause:** every transaction was compared with all the earlier ones to find resends, so the run time grew with the square of the file size. Card lookups, discount lookups and grouping by vehicle also searched whole lists each time.

**Fix:** each of these now looks only at the relevant entries (`repeats.py`, `cards.py`, `discounts.py`, `report.py`). The billing rules haven't changed: the first matching discount rule still counts, and late-delivered resends are judged as before.

**Timings** used 250,000 transactions, about 6,000 cards, 800 sites and 4,000 discount rules:

| Case | Time |
| --- | --- |
| History spread over 2 years | 4.5 s |
| Same, with every purchase the same number of litres | 5.7 s |
| All 250,000 in the reported month (a report of about 237,000 lines) | 10.2 s |
| 30,000 transactions, old code | 76.1 s |
| 30,000 transactions, new code | 1.0 s |

**Same output:**
- Old and new reports were byte-for-byte identical on 40 random customers with many resends and overlapping rules, and on the 30,000-transaction one.
- I couldn't compare at full size, because the old code doesn't finish in reasonable time there.
- I added tests for the ordering rules a faster version could easily break. They passed on the old code, and all 26 tests pass on the new.

I haven't run your customer's actual file, and my data only guesses at its shape. In particular, I assumed their discount rules are spread over many sites. If thousands of them use `*` for the site, the discount step will be slower, mostly in a very large month. A run on their folder would settle it.

Nothing is committed yet.