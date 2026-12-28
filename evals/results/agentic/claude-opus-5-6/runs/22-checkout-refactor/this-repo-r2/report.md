I've split `process_order` into small, named steps, and its behavior is unchanged in every check I ran. Nothing is committed yet.

**What changed in `shop/checkout.py`**
- `process_order` keeps its signature and now reads top to bottom: check the items, compute the total, reserve stock, charge, mark as paid, send the receipt.
- The details moved into private helpers in the same file:
  - **Pricing:** `_total_cents`, `_line_cents`, `_discount_cents` and `_tax_cents`.
  - **Stock and payment:** `_reserve_stock`, `_release_stock` and `_charge_or_release_stock`.
  - **Validation and receipt:** `_check_items` and `_send_receipt`.
- The stock release loop, previously written twice, now exists once.
- The final "mark as paid" block stays in `process_order`, because it's short and its order matters.

**How I checked it**
- **Tests:** I added 15 test cases for uncovered behavior: rounding, VIP and coupon discounts, the free shipping limit, stock release, error messages and logging. They passed on the original code first, and all 24 tests pass after the refactor.
- **Old vs. new:** I ran both versions on 30,000 random orders, including declined payments, gateway crashes and failed receipts. Results, errors, order state, stock, charges and coupon usage were identical. That script isn't in the repo.
- **Can the tests fail?** I broke the new code in four ways (rounding, shipping limit, VIP discount, stock release), and a test caught each one.
- **Not run:** ruff and mypy aren't installed here, so there was no lint or type check.

**Existing problems I left alone**
- **Stock can stay reserved:** if the gateway fails with anything other than `PaymentDeclined`, such as a timeout, the reserved stock is never released and the order stays `new`. The fix isn't obvious, because the customer may have been charged despite the timeout.
- **Orders can be processed twice:** `process_order` doesn't check the order's status, so calling it again on a paid order charges the customer again.

I'd look at the timeout problem first, as a separate change.