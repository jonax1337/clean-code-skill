import pytest

from tendril.errors import FreightRequired
from tendril.models import OrderLine
from tendril.shipping import delivery_days, shipping_fee
from tests.builders import ABROAD, order, product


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
