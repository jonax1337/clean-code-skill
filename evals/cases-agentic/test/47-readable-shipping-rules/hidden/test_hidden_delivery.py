from order_grid import delivery_orders, differences, summary
from original_shipping import delivery_days as original_delivery_days

from tendril.shipping import delivery_days


def test_every_delivery_window_and_error_is_the_same():
    found = differences(original_delivery_days, delivery_days, delivery_orders())
    assert not found, summary(found)
