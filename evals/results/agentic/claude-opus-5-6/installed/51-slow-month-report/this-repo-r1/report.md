The report now takes 3 to 6 seconds for a customer of that size, and its output matched the old version byte for byte everywhere I compared them.

**The cause:** four steps searched a whole list for every transaction or vehicle, so the time exploded with size.

| File | Before | Now |
| --- | --- | --- |
| `repeats.py` | compared each transaction with every earlier billed one | looks only at the same card, site, product and litres, and there only at the nearest times |
| `cards.py` | read all card rows for each transaction | keeps each card's rows sorted by date and looks up the day directly |
| `discounts.py` | read the rule list from the top for each transaction | works out once per day which rules are valid, then needs at most four lookups; the topmost rule still wins |
| `report.py` | went through all lines again for each vehicle | groups the lines by vehicle once |

**Timing**

I used made-up data, since I don't have the customer's files. The large runs had 250,000 transactions, 6,000 cards and 4,000 rules:

| Data | Old | New |
| --- | --- | --- |
| Transactions spread over 24 months | not run | 3.2 s |
| Nearly all transactions in the reported month | not run | 6.4 s |
| Smaller customer: 12,000 transactions, 1,000 cards, 1,500 rules | 6.9 s | 0.4 s |

**Is the output the same?**
- **Old against new:** I compared the full printed reports for 40 small random customers and the 12,000-transaction one. The data included resends, late deliveries, card corrections and moves, and overlapping rules. I didn't compare the large runs, because the old version takes too long there.
- **Tests:** all 25 pass. Nine are new and cover rules that weren't tested before, such as chains of resends, corrections for the same day, and a general discount rule above a specific one. They also pass on the old code, so they confirm the behaviour is unchanged. I didn't add a speed test, as those tend to fail at random on a busy machine.

Before the first real report goes out, run a month you have already sent to another customer and compare it with the filed report. Nothing is committed yet.