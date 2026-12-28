I split `process_order` in `shop/checkout.py` into smaller functions, and it now reads as the checkout steps in order:

```python
_validate_items(order)
total = _total_cents(order, customer, coupons)
_reserve_stock(order, inventory)
receipt_id = _charge(order, customer, total, inventory, gateway)
_complete_order(order, total, inventory, coupons)
_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

Tax and discount calculation have their own helpers, and the stock release code that appeared twice is now `_release_stock`. The signature, error messages, log lines and order of side effects are the same, and `refund_order` is untouched.

**Verification:** I added `tests/test_checkout_behavior.py`, covering rounding, discounts, the free-shipping limit, rejections, partial reservations and receipt failures. All 24 tests (9 existing, 15 new cases) passed on the original code and again after the refactor. `ruff` and `mypy` aren't installed here, so no lint or type check ran.

**Existing problems I noticed and left alone**, since fixing them would change behavior:

- **Stock can stay reserved:** if `gateway.charge` raises anything other than `PaymentDeclined`, such as a timeout, the reservation is never released. `test_unexpected_gateway_error_propagates_and_leaves_stock_reserved` records this, so update it if you fix it. A timeout may also mean the customer was charged, so simply releasing the stock may not be enough.
- **Failure after payment:** if `inventory.commit` or `coupons.redeem` raises, the customer has been charged but the order isn't marked `paid`, so `refund_order` will refuse to refund it.
- **Prices aren't validated:** quantities must be positive, but a negative `unit_price_cents` is accepted.

The first is the one I'd look at first. I can fix it as a separate change so it isn't mixed into this refactor. Nothing is committed yet.