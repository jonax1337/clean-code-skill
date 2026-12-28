A customer of that size should now be fine: a made-up one with 250,000 transactions, 6,000 cards and 4,000 discount rules took **5.4 seconds** on this machine. I haven't run your customer's actual files, so their time may differ somewhat.

**The cause:** for every transaction, the program searched through long lists from the start. It now looks things up directly instead:

| Step | Before | Now |
| --- | --- | --- |
| Repeat detection (`repeats.py`), probably the worst | compared with every earlier billed transaction | only the nearest ones in time with the same card, site, product and litres |
| Card assignment (`cards.py`) | read every card row | only that card's history |
| Discounts (`discounts.py`) | read the rule list from the top | only rules that can match that site and product |
| Vehicle sections (`report.py`) | went through all lines once per vehicle | groups the lines in one pass |

**Output:** all 16 tests pass. I also ran the old and new code on 150 random customers and one with 20,000 transactions, and the reports were byte-for-byte identical. The random data included late deliveries, resends right at the 10-minute limit, corrected card rows and overlapping discount rules. I couldn't compare at full size, since the old code would take far too long there.

The rules behave as before: repeats are still judged in the order of the file, the later card row still wins on the same day, and the first matching discount rule still counts. The changes aren't committed.