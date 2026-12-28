from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    id: str
    time: datetime
    card: str
    site: str
    product: str
    litres: Decimal
    amount: Decimal


@dataclass(frozen=True)
class Assignment:
    """From `since` on, the card belongs to this vehicle."""

    card: str
    since: date
    vehicle: str
    cost_centre: str


@dataclass(frozen=True)
class DiscountRule:
    site: str
    product: str
    first_day: date
    last_day: date | None
    percent: Decimal


@dataclass(frozen=True)
class Month:
    year: int
    month: int

    @classmethod
    def parse(cls, text: str) -> "Month":
        first_day = date.fromisoformat(f"{text}-01")
        return cls(first_day.year, first_day.month)

    def contains(self, time: datetime) -> bool:
        return (time.year, time.month) == (self.year, self.month)

    def __str__(self) -> str:
        return f"{self.year:04}-{self.month:02}"
