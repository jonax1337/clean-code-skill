The month report now takes about 5 seconds for a customer of that size. I measured this on made-up data: 250,000 transactions over two years, 6,000 cards and 4,000 discount rules. With all 250,000 transactions in a single month, it takes about 10 seconds. I haven't run it on the customer's real files.

**What was slow:** the report kept searching whole lists from the start.
- **Repeats:** this was the worst one. Every transaction was compared with all the ones kept before it. Now it's only compared with the closest ones in time for the same card, site, product and litres.
- **Cards, discounts and vehicles:** these are now looked up directly instead of scanning the full list each time.

**Is the output the same?** I ran the old and new versions on 61 generated customers, two months each, and every report was byte-for-byte identical. The data included late deliveries, repeats of repeats, card corrections, overlapping discount rules and cards without a vehicle. The largest of these had 8,000 transactions, as the old version is too slow to compare at full size.

All 21 tests pass. Five of them are new and cover rules that weren't tested before:
- transactions that arrive out of order
- a repeat of a repeat
- litres written as `40.0` or `40.00`
- card corrections for the same day
- the first matching discount rule winning over a more specific one further down

Before you send the new customer's first report, I'd compare one finished report from an existing customer with a fresh run, as a last check on real data. The changes aren't committed yet.