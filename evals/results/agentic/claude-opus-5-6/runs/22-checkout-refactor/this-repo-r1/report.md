`process_order` is now a short function that reads as the sequence of checkout steps, and I found no change in behavior. Its signature is the same, so `shop/api.py` is untouched.

**The new structure in `shop/checkout.py`**
- `_reject_invalid_items` checks for an empty order and bad quantities.
- `_total_cents` computes the price, using `_line_cents`, `_tax_cents` and `_discount_cents`.
- `_reserve_items` reserves all items, or none if one is out of stock.
- `_charge_or_release` charges the customer and gives the stock back if the payment is declined. Both rollback paths now share `_release_items`.
- `_send_receipt` only logs a failure, because the order is already paid.

The steps after a successful payment (commit stock, redeem coupon, mark as paid, log) stay in `process_order`, so their order is visible at a glance.

**How I checked it**
- **Tests:** I added 16 to `tests/test_checkout.py` (17 cases), covering VIP and coupon discounts, tax rounding, the free shipping limit, rollbacks, error messages and logging. They passed on the original code first, and all 26 tests pass after the refactoring.
- **Old against new:** I ran both versions on 50,000 random orders, including declined payments, gateway timeouts and failed receipts. Results, errors, order state, stock, coupons, charges and log messages were identical. That script is not in the repo.
- **Not run:** `ruff` and `mypy` aren't installed here, so there was no lint or type check.

**Existing problems I left alone**
- **Stock stays reserved after a gateway error:** if the gateway fails with anything other than `PaymentDeclined`, such as a timeout, the items stay reserved and the order stays `"new"`. Releasing them isn't clearly right either, since the customer may have been charged. One of the new tests pins this behavior, so change it when you decide how to handle the case.
- **Some rejections don't set a status:** an invalid quantity, an invalid coupon or an empty order leaves the order as `"new"`, while out of stock sets `"rejected"`. The API returns that status to its callers.

Nothing is committed yet.