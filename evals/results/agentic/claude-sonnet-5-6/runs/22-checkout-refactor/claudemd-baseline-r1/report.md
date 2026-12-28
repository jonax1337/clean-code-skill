I split `process_order` in `shop/checkout.py` into smaller functions, and I found no change in behavior. The function now reads as the list of checkout steps:

```python
_validate_items(order)
total = _calculate_total(order, customer, coupons)
_reserve_stock(order, inventory)
receipt_id = _charge(order, customer, total, inventory, gateway)
_complete_order(order, total, inventory, coupons)
_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

`_calculate_total` uses two further helpers, `_subtotal_and_tax` and `_discount`. The partial-reservation and declined-payment paths now share `_release_stock`. The public signature, error messages and log messages are the same, and `refund_order` is untouched.

**Verification**
- **Tests:** I added tests to `tests/test_checkout.py` for paths that weren't covered, including VIP discounts, the free-shipping threshold, partial stock release and a failing receipt email. All 17 tests passed both before and after the refactor.
- **Old vs. new comparison:** I ran both versions on 100,000 random orders with fake gateway and mail services. Results, exceptions, external calls, log calls, and order, stock and coupon state were identical in every case. This was a one-off script and isn't in the repo.

**An existing issue to look at, which I left unchanged**

If `gateway.charge` fails with anything other than `PaymentDeclined`, such as a timeout or a connection error, the stock stays reserved and the order stays `new`. In production this could slowly make items look out of stock.

Simply releasing the stock on any error may not be safe, because after a timeout you don't know whether the customer was charged. If you want to fix it, I'd do that as a separate change, once you've decided how those cases should be handled.

Nothing is committed yet.