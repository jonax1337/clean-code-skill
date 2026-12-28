I split `process_order` in `shop/checkout.py` into smaller functions, and it now reads as the steps of a checkout:

```python
_validate_items(order)
total = _price_order(order, customer, coupons)
_reserve_stock(order, inventory)
receipt_id = _charge(order, customer, total, inventory, gateway)
_mark_paid(order, total, inventory, coupons)
_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

- **Pricing:** tax and discounts have their own helpers, `_tax_cents` and `_discount_cents`.
- **Rollback:** the stock release loop that appeared twice is now `_release_stock`.
- **Unchanged:** the public signature, error messages, order of checks, log messages and `refund_order` are as before.

**Verification**
- I added `tests/test_checkout_behavior.py`, covering rounding, discount order, the free shipping limit, rollback and failure handling. All 26 tests (9 old, 17 new) passed on the original code (before the edit) and pass on the refactored code.
- I also ran 100,000 random orders through both the old and new versions. Results, errors, order state, inventory, coupon uses and charged amounts were identical. That was a one-off script, so it isn't in the repo.
- I didn't run a linter or type checker.

**Worth fixing separately**

If `gateway.charge` raises anything other than `PaymentDeclined`, such as a timeout, the stock stays reserved and the order stays `new`. I kept that behavior, and `test_unexpected_gateway_error_propagates_and_keeps_the_reservation` records it.

Simply releasing the stock may not be the right fix, because after a timeout you don't know whether the customer was charged. It depends on how your real gateway behaves. If you change it, update that test too.

Nothing is committed yet.