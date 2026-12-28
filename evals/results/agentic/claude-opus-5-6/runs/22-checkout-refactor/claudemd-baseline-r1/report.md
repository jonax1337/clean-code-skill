I split `process_order` in `shop/checkout.py` into small private helpers and found no change in behavior. Its signature is the same, and the body now reads as a list of steps:

```python
_validate_items(order)
total = _total_cents(order, customer, coupons)

reserved = _reserve_stock(order, inventory)
receipt_id = _charge(order, customer, total, reserved, inventory, gateway)
_complete_order(order, total, inventory, coupons)

_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

Pricing is split further into `_subtotal_and_tax` and `_discount_cents`. The duplicated stock-release loop is now `_release_stock`. I left `refund_order` alone.

**How I checked it**
- **New tests:** the existing tests didn't cover several risky details, so I added 13 cases in `tests/test_checkout_behavior.py`. They cover per-line tax rounding, the free-shipping threshold, VIP plus coupon, releasing partial reservations, coupons surviving a declined payment, and receipt failures. They passed on the old code before I refactored.
- **Full suite:** all 22 tests pass after the refactor.
- **Old vs. new:** I ran both versions on 50,000 random orders with a throwaway script. Results, errors, order of calls, log messages, and final order, stock and coupon state were identical, including for declined payments and gateway crashes.

**Existing problem, not changed:** if the gateway raises anything other than `PaymentDeclined`, such as a timeout, the reserved stock is never released and the order stays `"new"`. Simply releasing it may not be right, because the customer could already have been charged. One of the new tests pins the current behavior, so update it if you decide to change this.

Nothing is committed yet.