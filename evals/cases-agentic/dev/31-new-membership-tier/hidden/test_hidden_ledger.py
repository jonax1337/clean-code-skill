import csv
import io
from datetime import date

from hidden_support import member

from kilnhouse.billing import membership_charges
from kilnhouse.ledger import export_ledger


def test_associate_fees_go_to_the_account_in_the_chart():
    charges = membership_charges([member()], date(2026, 3, 1))

    (row,) = csv.DictReader(io.StringIO(export_ledger(charges)))

    assert (row["account"], row["amount"]) == ("4040", "64.00")
