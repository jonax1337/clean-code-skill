I split `process_order` into small, named steps, and I found no change in behavior. The public signature is the same, so `shop/api.py` didn't need touching. The body now reads as a summary:

```python
_reject_invalid_items(order.items)
total = _total_cents(order, customer, coupons)

_reserve_stock(order, inventory)
receipt_id = _charge_or_release_stock(order, customer, total, inventory, gateway)
_complete_order(order, total, inventory, coupons)

_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

Pricing is split further into line price, tax and discount helpers. The stock release loop that appeared twice is now one function. I kept the comment about per-line tax rounding.

**How I checked it**
- **New tests:** I added 20 test cases in `tests/test_checkout_characterization.py` and ran them against the original code first. They cover rounding, the free-shipping threshold, VIP plus coupon, partial stock rollback, failed receipts and similar cases.
- **Test suite:** `pytest` gives 29 passed, both before and after the refactoring.
- **Old vs. new:** I ran both versions on 50,000 random orders. Results, errors, order state, stock, coupons, and gateway and notifier calls were identical. That script was throwaway and is not in the repo.
- **Not run:** ruff and mypy aren't installed here, so there was no lint or type check.

**An existing problem I left alone:** if the payment gateway fails with anything other than `PaymentDeclined`, such as a timeout, the reserved stock is never released and the order stays `"new"`. I pinned this in a test with `known_quirk` in its name. It needs its own fix, because after a timeout you can't tell whether the customer was charged.

`shop/checkout.py` grew by 40 lines net, mostly function signatures and spacing. Nothing is committed yet.