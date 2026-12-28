The report is now fast enough for a customer of that size: a generated one with 250,000 transactions, 6,000 cards and 4,000 discount rules took **5 seconds**. I haven't run it on their actual file.

**Why it was slow:** repeat detection compared each transaction with every earlier billed one, which is billions of comparisons at 250,000. Card lookups, discount lookups and vehicle sections also searched whole lists each time.

**What changed:** each of those now looks only at the relevant entries: the same purchase, the same card, the matching site and product rules, or the vehicle's own lines. The rules for what gets billed are the same, including "first discount rule wins" and the later card row correcting an earlier one.

**How I checked that the output is unchanged:**
- **Tests:** I added tests for those ordering rules and the repeat window, and ran them on the old code first. `python -m pytest` gives 26 passed both before and after the change.
- **Old against new:** 40 small random customers and one with 30,000 transactions, 6,000 cards and 4,000 rules gave byte-identical reports. On the 30,000 one, the old code took 72 s and the new one 1.7 s.
- **Full size:** I didn't run the old code on the 250,000 file, so there is no old-against-new comparison at that size.

My test data was invented (800 sites, transactions spread over 15 months), so their run time may differ somewhat. Since the reports go straight to accounting, I'd also compare old and new output on a real month from one or two existing customers before sending anything out.

The changes are in your working tree, not committed.