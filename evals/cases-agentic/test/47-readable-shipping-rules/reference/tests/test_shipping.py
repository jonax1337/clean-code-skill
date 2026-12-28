import pytest

from tendril.errors import FreightRequired, ShippingError
from tendril.models import OrderLine
from tendril.shipping import delivery_days, shipping_fee
from tests.builders import ABROAD, HOME, ISLANDS, order, product


def test_small_home_order_pays_the_lowest_fee():
    assert shipping_fee(order()) == 490


def test_large_home_order_ships_free():
    assert shipping_fee(order(OrderLine(product(price_cents=8000), 1))) == 0


def test_express_abroad():
    assert shipping_fee(order(address=ABROAD), "express") == 2490


def test_too_heavy_for_a_parcel():
    with pytest.raises(FreightRequired):
        shipping_fee(order(OrderLine(product(weight_g=10_500), 3)))


def test_standard_delivery_at_home():
    assert delivery_days(order()) == (1, 3)


def weighing(weight_g: int, **overrides):
    return order(OrderLine(product(weight_g=weight_g), 1), **overrides)


def worth(price_cents: int, **overrides):
    return order(OrderLine(product(price_cents=price_cents), 1), **overrides)


@pytest.mark.parametrize(
    ("service", "address", "weight_g", "fee"),
    [
        ("standard", HOME, 2000, 490),
        ("standard", HOME, 2001, 790),
        ("standard", HOME, 10_000, 790),
        ("standard", HOME, 10_001, 1390),
        ("standard", HOME, 30_000, 1390),
        ("standard", ISLANDS, 2000, 490 + 650),
        ("standard", ABROAD, 2000, 1290),
        ("standard", ABROAD, 10_000, 1890),
        ("standard", ABROAD, 10_001, 3290),
        ("express", HOME, 1999, 1190),
        ("express", HOME, 2000, 1690),
        ("express", HOME, 10_000, 2690),
        ("express", ABROAD, 2000, 3490),
        ("express", ABROAD, 10_000, 5490),
    ],
)
def test_fee_by_weight(service, address, weight_g, fee):
    assert shipping_fee(weighing(weight_g, address=address), service) == fee


@pytest.mark.parametrize(
    ("address", "member", "goods_cents", "fee"),
    [
        (HOME, False, 7499, 490),
        (HOME, False, 7500, 0),
        (HOME, True, 3999, 490),
        (HOME, True, 4000, 0),
        (ISLANDS, False, 7500, 650),
        (ABROAD, True, 15_000, 1290),
        (ABROAD, False, 15_001, 0),
    ],
)
def test_free_standard_shipping(address, member, goods_cents, fee):
    assert shipping_fee(worth(goods_cents, address=address, member=member)) == fee


def test_free_shipping_looks_at_the_discounted_goods():
    assert shipping_fee(worth(8000, discount_cents=501)) == 490


@pytest.mark.parametrize(("weight_g", "fee"), [(1999, 1012), (2000, 1437), (10_000, 2287)])
def test_member_discount_on_express_is_rounded_down(weight_g, fee):
    assert shipping_fee(weighing(weight_g, member=True), "express") == fee


@pytest.mark.parametrize(("quantity", "surcharge"), [(1, 900), (3, 2700), (4, 2700)])
def test_bulky_surcharge_is_capped_and_never_discounted(quantity, surcharge):
    trellis = OrderLine(product(bulky=True, price_cents=100, weight_g=100), quantity)

    assert shipping_fee(order(trellis)) == 490 + surcharge
    assert shipping_fee(order(trellis, member=True), "express") == 1012 + surcharge


@pytest.mark.parametrize("function", [shipping_fee, delivery_days])
def test_rejects_what_cannot_be_shipped(function):
    with pytest.raises(ShippingError, match="unknown service: overnight"):
        function(order(), "overnight")
    with pytest.raises(ShippingError, match="not available on the islands"):
        function(order(address=ISLANDS), "express")


@pytest.mark.parametrize(
    ("service", "address", "plain", "heavy", "bulky"),
    [
        ("standard", HOME, (1, 3), (1, 4), (1, 4)),
        ("standard", ISLANDS, (3, 5), (3, 6), (3, 6)),
        ("standard", ABROAD, (4, 7), (4, 9), (4, 9)),
        ("express", HOME, (1, 1), (1, 1), (2, 2)),
        ("express", ABROAD, (2, 3), (2, 3), (3, 4)),
    ],
)
def test_delivery_window(service, address, plain, heavy, bulky):
    trellis = OrderLine(product(bulky=True), 1)

    assert delivery_days(weighing(20_000, address=address), service) == plain
    assert delivery_days(weighing(20_001, address=address), service) == heavy
    assert delivery_days(order(trellis, address=address), service) == bulky


def test_longest_lead_time_delays_delivery_and_costs_members_their_head_start():
    made_to_order = [OrderLine(product(lead_days=days), 1) for days in (2, 5)]

    assert delivery_days(order(member=True)) == (1, 2)
    assert delivery_days(order(*made_to_order, member=True)) == (6, 8)


def test_freight_order_still_has_a_delivery_window():
    assert delivery_days(weighing(31_000)) == (1, 4)
