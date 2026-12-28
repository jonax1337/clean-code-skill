I split `process_order` into smaller functions, and it now reads as the list of checkout steps:

```python
_validate_items(order)
total = _total_cents(order, customer, coupons)
_reserve_stock(order, inventory)
receipt_id = _charge(order, customer, total, inventory, gateway)
_mark_paid(order, total, inventory, coupons)
_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

Tax rounding and discounts have their own small helpers (`_tax_cents`, `_discount_cents`). The two copies of the stock-release loop are now one `_release_stock`. The signature of `process_order`, the error and log messages and the order of side effects are unchanged, and I didn't touch `refund_order`.

**How I checked that behavior didn't change**
- I added 15 test cases to `tests/test_checkout.py`, covering discounts, the free-shipping limit, per-line rounding, partial rollback and failure paths. All 24 tests passed both before and after the refactor.
- I also ran the old and new versions side by side on 100,000 random orders, including declined payments, gateway timeouts and failed receipts. Results, errors, gateway and mail calls, order status, stock movements and coupon counts were identical. Most of these orders were rejected ones; 1,831 completed successfully. That script was temporary and I removed it.

The changes are not committed.

**One thing to look at separately**
If `gateway.charge` fails with anything other than `PaymentDeclined`, such as a timeout, the stock stays reserved and the order stays `new`. I kept that behavior, and a test now records it. Simply releasing the stock may be wrong, because after a timeout the customer might already have been charged. If you want it changed, decide how to confirm the charge status first.