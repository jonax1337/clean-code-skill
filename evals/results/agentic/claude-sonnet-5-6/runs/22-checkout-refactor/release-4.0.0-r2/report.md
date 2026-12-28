I split `process_order` into smaller functions, and it now reads as a list of steps:

```python
_validate_items(order)
total = _total_cents(order, customer, coupons)
_reserve_stock(order, inventory)
receipt_id = _charge_reserved_order(order, customer, total, inventory, gateway)
_finalize_paid_order(order, total, inventory, coupons)
_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

Pricing is further split into small helpers for line totals, tax, discounts and shipping. The stock release loop that appeared twice is now one function, `_release_stock`. The signature of `process_order`, the error and log messages and `refund_order` are unchanged.

**Behavior check:** before touching the code, I added tests in `tests/test_checkout_characterization.py` for what the existing tests missed, such as tax rounding, discount order, the free-shipping threshold, stock rollback and receipt failures. `python -m pytest -q` gave 30 passed (9 old, 21 new cases) both before and after the refactor. Nothing is committed yet.

**Something to fix separately:** stock is only released on `OutOfStock` or `PaymentDeclined`. If `gateway.charge` raises anything else, such as a timeout, the items stay reserved and the order stays `new`. I kept that behavior, and one of the new tests documents it.

Fixing it needs a decision from you, because after a timeout you may not know whether the customer was charged. Releasing the stock automatically could be wrong, so you might want to mark the order for reconciliation instead. When you change it, update that test too.