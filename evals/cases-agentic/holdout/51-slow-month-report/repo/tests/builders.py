from datetime import date, datetime
from decimal import Decimal

from fuelbook.models import Assignment, DiscountRule, Transaction


def transaction(
    id: str = "T-1",
    time: str = "2026-03-02T08:00",
    card: str = "C-01",
    site: str = "S-1",
    product: str = "diesel",
    litres: str = "40.00",
    amount: str = "60.00",
) -> Transaction:
    return Transaction(
        id, datetime.fromisoformat(time), card, site, product, Decimal(litres), Decimal(amount)
    )


def assignment(
    card: str = "C-01", since: str = "2026-01-01", vehicle: str = "VAN-1", cost_centre: str = "deliveries"
) -> Assignment:
    return Assignment(card, date.fromisoformat(since), vehicle, cost_centre)


def rule(
    site: str = "*",
    product: str = "*",
    first_day: str = "2026-01-01",
    last_day: str | None = None,
    percent: str = "2",
) -> DiscountRule:
    return DiscountRule(
        site,
        product,
        date.fromisoformat(first_day),
        date.fromisoformat(last_day) if last_day else None,
        Decimal(percent),
    )
