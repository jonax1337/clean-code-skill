from dataclasses import dataclass
from datetime import date

from tendril.errors import FreightRequired
from tendril.models import Order
from tendril.shipping import delivery_days, shipping_fee
from tendril.workdays import add_workdays


@dataclass(frozen=True)
class Quote:
    reference: str
    goods_cents: int
    shipping_cents: int | None
    """None when the order needs freight and the office has to agree a fee."""
    earliest: date
    latest: date

    @property
    def total_cents(self) -> int | None:
        if self.shipping_cents is None:
            return None
        return self.goods_cents + self.shipping_cents


def build_quote(order: Order, service: str = "standard") -> Quote:
    try:
        fee = shipping_fee(order, service)
    except FreightRequired:
        fee = None
    earliest, latest = delivery_days(order, service)
    return Quote(
        reference=order.reference,
        goods_cents=order.subtotal_cents - order.discount_cents,
        shipping_cents=fee,
        earliest=add_workdays(order.placed_on, earliest),
        latest=add_workdays(order.placed_on, latest),
    )


def format_quote(quote: Quote) -> str:
    return "\n".join(
        [
            f"Order {quote.reference}",
            f"  goods     {_money(quote.goods_cents)}",
            f"  shipping  {_money(quote.shipping_cents)}",
            f"  total     {_money(quote.total_cents)}",
            f"  delivery  {quote.earliest.isoformat()} to {quote.latest.isoformat()}",
        ]
    )


def _money(cents: int | None) -> str:
    if cents is None:
        return "on request"
    return f"{cents // 100}.{cents % 100:02d}"
