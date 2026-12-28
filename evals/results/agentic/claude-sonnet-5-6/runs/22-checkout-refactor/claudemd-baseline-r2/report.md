I split `process_order` into smaller functions, and it now reads as the list of checkout steps:

```python
_validate_items(order)
total = _calculate_total(order, customer, coupons)
_reserve_stock(order, inventory)
receipt_id = _charge_customer(order, customer, total, inventory, gateway)
_finalize_order(order, total, inventory, coupons)
_send_receipt(order, customer, receipt_id, notifier)
```

The price calculation is further split into `_subtotal_and_tax` and `_discount`, and both rollback paths now share `_release_stock`. The signature and `refund_order` are unchanged. Nothing is committed.

**Checks**
- **Tests:** I added 8 test cases for paths that weren't covered, including VIP discount, free shipping threshold, tax rounding, partial rollback and a failing receipt. All 17 tests passed on the old code and pass on the final version.
- **Old against new:** I ran both versions on 200,000 random scenarios with in-memory fakes, some with injected errors. Return values, exceptions, order state, inventory and coupon changes, call order and log messages all matched. After that run, I only changed the line endings of `checkout.py`.

The one difference I know of is that the two log messages now come from helper functions. That only matters if your log format or alerts use the function name (`funcName`).

**Existing behavior you might want to fix**

I kept these as they were, since you asked for no behavior changes:
- **Stock can stay reserved:** it is only released on `OutOfStock` while reserving, or `PaymentDeclined` while charging. Any other error, such as a gateway timeout, leaves the items reserved.
- **Charged but not marked paid:** if committing stock or redeeming the coupon fails after the charge, the customer has paid but the order never becomes `paid`. `refund_order` will then refuse to refund it.

These would be worth a separate change. A gateway timeout needs care, because the charge may have gone through.