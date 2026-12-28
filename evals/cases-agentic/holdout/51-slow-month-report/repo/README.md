# fuelbook

Prints the monthly fuel card report that goes out to a fleet customer.

    python -m fuelbook.cli examples/harbour-couriers 2026-03

## Customer folder

| File | Content |
| --- | --- |
| `transactions.csv` | Every card transaction since the customer joined, in the order the terminals delivered them. Terminals that were offline deliver late, so the times are not in order. |
| `cards.csv` | Which vehicle and cost centre a card belongs to, and since when. Rows are only ever appended: a card that moves gets another row, and so does a correction. |
| `discounts.csv` | The discount agreement, in the order it was negotiated. `*` stands for any site or any product, an empty `last_day` for "until further notice". |

## How the report is calculated

- Terminals resend a transaction when they get no receipt, each time with a new id and the time of the resend.
  `fuelbook/repeats.py` decides what counts as a repeat. Repeats are not billed, only counted at the end of the
  report.
- A transaction belongs to the vehicle the card was assigned to on that day. Transactions of cards without an
  assignment are listed separately.
- The discount list is read from top to bottom and the first rule that applies counts.
- The discount is rounded to cents per transaction; totals add up the rounded amounts.

## Layout

- `fuelbook/loader.py`: reads the customer folder.
- `fuelbook/repeats.py`, `cards.py`, `discounts.py`: the rules above, one module each.
- `fuelbook/report.py`: puts the month together; `fuelbook/render.py` turns it into text.
- `fuelbook/cli.py`: command line entry point.

The project uses the standard library only.

## Tests

    python -m pytest
