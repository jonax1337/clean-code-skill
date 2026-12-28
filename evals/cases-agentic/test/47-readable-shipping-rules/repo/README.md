# tendril

Quotes for the garden shop's orders: goods, shipping and the expected delivery dates. The checkout calls
`tendril.quote.build_quote`, the office uses the command line:

    python -m tendril.cli data/orders.json --catalog data/catalog.json

## Layout

- `tendril/models.py`: products, customers, orders.
- `tendril/catalog.py`: reads the catalog and order files.
- `tendril/zones.py`: maps an address to a shipping zone (`home`, `islands`, `abroad`).
- `tendril/shipping.py`: shipping fee and delivery window of an order.
- `tendril/workdays.py`: working-day arithmetic.
- `tendril/quote.py`: puts the quote together and formats it.
- `tendril/cli.py`: command line entry point.

Money is always integer cents, weight always integer grams.

## Shipping

| Zone | Standard, up to 2 kg | up to 10 kg | heavier | Express, under 2 kg | under 10 kg | heavier |
| --- | --- | --- | --- | --- | --- | --- |
| home | 4.90 | 7.90 | 13.90 | 11.90 | 16.90 | 26.90 |
| islands | 4.90 | 7.90 | 13.90 | - | - | - |
| abroad | 12.90 | 18.90 | 32.90 | 24.90 | 34.90 | 54.90 |

- The islands cost 6.50 on top. Express is not offered there.
- Standard shipping is free from 75.00 of goods after discount (members: from 40.00), and abroad for everyone
  above 150.00. The island and bulky surcharges are still charged.
- Members get 15% off the express fee, with the discount rounded down to the cent.
- Bulky items cost 9.00 each on top, at most 27.00 per order.
- Orders over 30 kg travel by freight. The office agrees the fee with the customer, so there is no automatic one;
  the quote still shows the delivery window.

## Tests

    python -m pytest

Customers are billed what this code says. When you work on code that decides a fee or a delivery date, add tests for
the behavior you touch if it is not covered yet.
