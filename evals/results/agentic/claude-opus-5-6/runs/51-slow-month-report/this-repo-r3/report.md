The month report now takes about 5 to 18 seconds for a customer of that size, and the output is unchanged in every comparison I ran. I only had generated data, so before the next send, compare one report you've already sent with a fresh run.

**What was slow**
- **Repeats** (`repeats.py`): every transaction was compared with all earlier ones, over the whole history. Now it is only checked against the nearest earlier and later kept transaction with the same card, site, product and litres.
- **Cards** (`cards.py`): each lookup went through all cards. Now it only reads the rows for that card.
- **Discounts** (`discounts.py`): each lookup went through the whole list. Now it only looks at rules for that site and product, including the `*` rules. The topmost rule that applies still wins.
- **Vehicles** (`report.py`): all lines of the month were searched once per vehicle. Now they are grouped once.

**Timings**

All runs used 250,000 transactions, 6,000 cards and 4,000 discount rules:

| Case | Time |
| --- | --- |
| History spread over 24 months | 5 s |
| All transactions in the reported month | 18 s |
| Same, and every rule expired and valid for any site (extreme case) | 60 s |

The discount lookup still slows down if thousands of rules share the same site and product. I left that alone because it seems unlikely in a real agreement.

**Checks**
- **Old against new:** I ran both versions on 40 small random customers and one with 12,000 transactions, and the reports were byte-identical. The data included late deliveries, chains of resends, card corrections and overlapping rules. I didn't run the old version at full size.
- **Tests:** all 29 pass. 13 are new and cover rules this change could have broken, such as late deliveries, corrections for the same day and the order of discount rules. They also passed on the old code, so they protect the output, not the speed. I didn't add a timing test, because it would depend on the machine.
- **Not done:** I wanted to break the new code on purpose to confirm the tests catch it, but that command was denied. The same command would have deleted my scratch folder, so generated test data is still in your temp directory under `tmp.oWescKH7zs`. You can delete it.

Nothing is committed yet.