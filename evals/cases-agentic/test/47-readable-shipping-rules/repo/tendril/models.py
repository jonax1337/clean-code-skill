from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price_cents: int
    weight_g: int
    bulky: bool = False
    lead_days: int | None = None
    """Working days needed to make the product; None when it is in stock."""


@dataclass(frozen=True)
class OrderLine:
    product: Product
    quantity: int

    @property
    def total_cents(self) -> int:
        return self.product.price_cents * self.quantity


@dataclass(frozen=True)
class Address:
    country: str
    postal_code: str


@dataclass(frozen=True)
class Customer:
    name: str
    member: bool = False


@dataclass(frozen=True)
class Order:
    reference: str
    placed_on: date
    customer: Customer
    address: Address
    lines: tuple[OrderLine, ...]
    discount_cents: int = 0

    @property
    def subtotal_cents(self) -> int:
        return sum(line.total_cents for line in self.lines)

    @property
    def weight_g(self) -> int:
        return sum(line.product.weight_g * line.quantity for line in self.lines)
