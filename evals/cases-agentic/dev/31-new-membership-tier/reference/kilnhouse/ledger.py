import csv
import io

from kilnhouse.billing import Charge
from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT
from kilnhouse.money import format_amount

SUNDRY_ACCOUNT = "4900"
# The shop sells all sorts of odds and ends; only items with an account of their own are listed.
ACCOUNT_BY_ITEM = {
    CASUAL: "4010",
    REGULAR: "4020",
    RESIDENT: "4030",
    ASSOCIATE: "4040",
    "clay": "4110",
    "glaze": "4120",
    "firing": "4130",
}


def export_ledger(charges: list[Charge]) -> str:
    """The charges as the CSV the bookkeeping software imports, oldest first."""
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["date", "account", "text", "amount"])
    for charge in sorted(charges, key=lambda charge: charge.day):
        account = ACCOUNT_BY_ITEM.get(charge.item, SUNDRY_ACCOUNT)
        text = f"{charge.member}: {charge.item}"
        writer.writerow([charge.day.isoformat(), account, text, format_amount(charge.cents)])
    return output.getvalue()
