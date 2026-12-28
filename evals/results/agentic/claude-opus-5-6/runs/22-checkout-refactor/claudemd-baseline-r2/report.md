I've split `process_order` into small private helpers in `shop/checkout.py`, and its behavior matched the original in every check I ran. Its signature is the same, and I didn't touch `refund_order` or any other module. Nothing is committed yet.

The function now reads as a list of steps:

```python
_validate_items(order.items)
total = _total_cents(order, customer, coupons)

_reserve_stock(order, inventory)
receipt_id = _charge(order, customer, total, inventory, gateway)
_complete_order(order, total, inventory, coupons)

_send_receipt(order, customer, receipt_id, notifier)
return receipt_id
```

Each step handles its own failure: `_reserve_stock` undoes partial reservations, `_charge` gives the stock back if the payment is declined, and `_send_receipt` only logs errors. Tax and discount calculations also have their own helpers.

**How I checked it**
- **New tests:** the existing tests missed several branches, so I added 9 test cases and ran them on the original code first. They cover:
  - invalid quantities and coupons
  - per-line tax rounding
  - VIP discount combined with a coupon
  - the free shipping threshold
  - partial stock release
  - coupons after a declined payment
  - receipt failures
- **Test suite:** all 18 tests pass, before and after the refactor.
- **Old vs. new:** I ran both versions on 50,000 random orders, including declined payments, gateway crashes and receipt failures. Results, errors, order state, stock operations, coupon use, external calls and log messages were all identical. That was a throwaway script, so it isn't in the repo.

**Existing problem, left as is:** if `gateway.charge` fails with anything other than `PaymentDeclined`, such as a timeout, the stock stays reserved and the order keeps its status `"new"`. Simply releasing the stock may not be right, because the customer could have been charged before the timeout. That needs its own decision and a separate change.