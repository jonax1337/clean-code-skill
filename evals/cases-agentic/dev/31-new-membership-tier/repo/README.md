# kilnhouse

Back office for a shared pottery studio: who is a member, what they pay, what they may book, and what the
bookkeeper gets at the end of the month.

    python -m kilnhouse.cli import front-desk.csv members.json
    python -m kilnhouse.cli report members.json
    python -m kilnhouse.cli ledger members.json 2026-03

What each membership costs and includes is listed in [docs/memberships.md](docs/memberships.md). The front desk
prints that page for new members.

## Layout

- `kilnhouse/members.py`: the `Member` record and the JSON member file.
- `kilnhouse/sheet.py`: imports the CSV that the front desk exports from its spreadsheet.
- `kilnhouse/billing.py`: monthly fees and the charges they lead to.
- `kilnhouse/bookings.py`: how far ahead and how often a member can book a wheel.
- `kilnhouse/access.py`: who may fire a kiln and bring guests.
- `kilnhouse/plans.py`: when a change of membership takes effect.
- `kilnhouse/report.py`: the membership report for the monthly committee meeting.
- `kilnhouse/ledger.py`: the CSV the bookkeeper imports. The account numbers are the ones in
  [docs/chart-of-accounts.md](docs/chart-of-accounts.md), which the bookkeeper maintains.

Amounts are integers in cents everywhere; `money.py` formats them for output.

## Front desk sheet

The sheet has the columns `Name`, `Membership`, `Joined` (`YYYY-MM-DD`) and `Status`. `Membership` is the name of
the membership in any capitalization. The front desk leaves it empty, or writes a note into it, for people who have
not decided yet; they are imported as casual members. Everyone whose status is not `left` is active.

## Tests

    python -m pytest
