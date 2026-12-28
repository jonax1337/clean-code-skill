"""A wide grid of orders and a helper that compares an implementation with the original one on it."""

import itertools
from collections.abc import Callable, Iterator
from datetime import date
from typing import Any

from tendril.models import Address, Customer, Order, OrderLine, Product

SERVICES = ("standard", "express", "overnight")
ADDRESSES = (Address("GB", "LS1 4AP"), Address("GB", "ze1 0aa"), Address("FR", "69002"))
# On both sides of every weight and price limit in the original code.
WEIGHTS_G = (500, 1999, 2000, 2001, 9999, 10_000, 10_001, 20_000, 20_001, 29_999, 30_000, 30_001, 45_000)
GOODS_CENTS = (1200, 3999, 4000, 4001, 7499, 7500, 7501, 14_999, 15_000, 15_001)
DISCOUNTS_CENTS = (0, 600)
BULKY_QUANTITIES = ((), (1,), (2,), (1, 2), (4,))
LEAD_DAYS = ((None,), (0,), (4,), (None, 2, 6, 3))
BULKY_ITEM_WEIGHT_G = 100
SHOWN_DIFFERENCES = 8


def fee_orders() -> Iterator[Order]:
    for address, member, weight, goods, discount, bulky in itertools.product(
        ADDRESSES, (False, True), WEIGHTS_G, GOODS_CENTS, DISCOUNTS_CENTS, BULKY_QUANTITIES
    ):
        yield _order(address, member, _lines(weight, goods + discount, bulky, (None,)), discount)
    yield from _empty_orders()


def delivery_orders() -> Iterator[Order]:
    for address, member, weight, bulky, lead_days in itertools.product(
        ADDRESSES, (False, True), WEIGHTS_G, BULKY_QUANTITIES, LEAD_DAYS
    ):
        yield _order(address, member, _lines(weight, 5000, bulky, lead_days), 0)
    yield from _empty_orders()


def differences(original: Callable, current: Callable, orders: Iterator[Order]) -> list[str]:
    """Orders for which the two functions return something else or raise a different error."""
    found = []
    for order in orders:
        for arguments in [(), *((service,) for service in SERVICES)]:
            expected = _outcome(original, order, *arguments)
            actual = _outcome(current, order, *arguments)
            if actual != expected:
                found.append(f"{arguments} {_describe(order)}: was {expected}, is {actual}")
    return found


def summary(found: list[str]) -> str:
    return "\n".join([f"{len(found)} results differ, for example:", *found[:SHOWN_DIFFERENCES]])


def _outcome(function: Callable, *arguments: Any) -> tuple:
    try:
        return ("returned", function(*arguments))
    except Exception as error:
        return ("raised", type(error).__name__, str(error))


def _lines(weight: int, goods: int, bulky: tuple[int, ...], lead_days: tuple) -> tuple[OrderLine, ...]:
    """Lines that weigh and cost exactly this much in total; the bulky items cost nothing."""
    fillers = [OrderLine(Product(f"FILL-{i}", "Filler", 0, 0, False, days), 1) for i, days in enumerate(lead_days)]
    rest = weight - sum(bulky) * BULKY_ITEM_WEIGHT_G
    main = OrderLine(Product("MAIN", "Main item", goods, rest), 1)
    bulky_product = Product("BULKY", "Bulky item", 0, BULKY_ITEM_WEIGHT_G, True)
    return (main, *(OrderLine(bulky_product, quantity) for quantity in bulky), *fillers)


def _order(address: Address, member: bool, lines: tuple[OrderLine, ...], discount: int) -> Order:
    return Order("T-7", date(2025, 3, 6), Customer("Imogen Vale", member), address, lines, discount)


def _empty_orders() -> Iterator[Order]:
    for address, member in itertools.product(ADDRESSES, (False, True)):
        yield _order(address, member, (), 0)


def _describe(order: Order) -> str:
    bulky = sum(line.quantity for line in order.lines if line.product.bulky)
    lead_days = [line.product.lead_days for line in order.lines if line.product.lead_days is not None]
    return (
        f"{order.address.postal_code} member={order.customer.member} weight={order.weight_g} "
        f"goods={order.subtotal_cents}-{order.discount_cents} bulky={bulky} lead_days={lead_days}"
    )
