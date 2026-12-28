from datetime import date

from tendril.models import OrderLine
from tendril.quote import build_quote, format_quote
from tests.builders import order, product


def test_quote_adds_shipping_to_the_discounted_goods():
    quote = build_quote(order(OrderLine(product(), 2), discount_cents=150))

    assert quote.goods_cents == 1850
    assert quote.total_cents == 1850 + 490


def test_quote_counts_working_days_from_the_order_date():
    quote = build_quote(order())

    assert (quote.earliest, quote.latest) == (date(2025, 3, 7), date(2025, 3, 11))


def test_freight_order_is_quoted_without_a_fee():
    text = format_quote(build_quote(order(OrderLine(product(weight_g=31_000), 1))))

    assert "shipping  on request" in text
    assert "total     on request" in text
