from order_grid import differences, fee_orders, summary
from original_shipping import shipping_fee as original_shipping_fee

from tendril.shipping import shipping_fee


def test_every_fee_and_error_is_the_same():
    found = differences(original_shipping_fee, shipping_fee, fee_orders())
    assert not found, summary(found)
