I've split `process_order` into small helper functions, and all the behavior I tested is unchanged. The function now reads as the steps of a checkout: check items, compute total, reserve stock, charge, mark as paid, send receipt. Its signature is the same, so `shop/api.py` didn't need any changes.

**New helpers in `shop/checkout.py`**
- **Validation:** `_check_items`
- **Pricing:** `_total_cents`, which uses `_tax_cents`, `_discount_cents` and `_shipping_cents`
- **Stock:** `_reserve_stock` and `_release_stock`; the release loop used to be written out twice
- **Receipt:** `_send_receipt`

I left the payment-declined handling in `process_order` on purpose, so you can see the reserve, charge and release sequence in one place.

**How I checked it**
- The 9 existing tests didn't cover VIP discounts, the free-shipping threshold, tax rounding, invalid quantities or coupons, partial stock rollback or a failed receipt.
- I added tests for these in `tests/test_checkout_characterization.py` and ran them against the original code before refactoring.
- The full suite gave 25 passed before the refactor and 25 passed after it. `ruff` and `mypy` aren't installed here, so I ran no linter or type check.

**Possible bug, not changed:** if the gateway fails with anything other than `PaymentDeclined`, such as a timeout, the error propagates but the stock stays reserved and the order stays `"new"`. I pinned this in a test marked as possibly unintended. Simply releasing the stock may not be the right fix, because after a timeout the customer might already have been charged.

Nothing is committed yet.