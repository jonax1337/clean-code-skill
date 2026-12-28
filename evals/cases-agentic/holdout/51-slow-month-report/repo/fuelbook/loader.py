import csv
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from fuelbook.cards import CardRegister
from fuelbook.discounts import DiscountTable
from fuelbook.models import Assignment, DiscountRule, Transaction


@dataclass(frozen=True)
class Customer:
    transactions: list[Transaction]
    cards: CardRegister
    discounts: DiscountTable


def load_customer(folder: Path) -> Customer:
    return Customer(
        transactions=[_transaction(row) for row in _rows(folder / "transactions.csv")],
        cards=_load_cards(folder / "cards.csv"),
        discounts=DiscountTable(_discount_rule(row) for row in _rows(folder / "discounts.csv")),
    )


def _load_cards(path: Path) -> CardRegister:
    cards = CardRegister()
    for row in _rows(path):
        cards.add(
            Assignment(row["card"], date.fromisoformat(row["since"]), row["vehicle"], row["cost_centre"])
        )
    return cards


def _transaction(row: dict[str, str]) -> Transaction:
    return Transaction(
        id=row["id"],
        time=datetime.fromisoformat(row["time"]),
        card=row["card"],
        site=row["site"],
        product=row["product"],
        litres=Decimal(row["litres"]),
        amount=Decimal(row["amount"]),
    )


def _discount_rule(row: dict[str, str]) -> DiscountRule:
    return DiscountRule(
        site=row["site"],
        product=row["product"],
        first_day=date.fromisoformat(row["first_day"]),
        last_day=date.fromisoformat(row["last_day"]) if row["last_day"] else None,
        percent=Decimal(row["percent"]),
    )


def _rows(path: Path) -> Iterator[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)
