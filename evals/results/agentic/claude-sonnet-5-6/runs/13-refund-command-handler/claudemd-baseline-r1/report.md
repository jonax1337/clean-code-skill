I added `RefundOrder(orderId, amount)` and registered it on the command bus. All 27 tests pass with `java tools/RunTests.java`, including 7 new refund tests.

**Rules, as implemented in `RefundOrderHandler`:**
- Only `SHIPPED` or `DELIVERED` orders can be refunded. Any other status fails with `INVALID_STATE`.
- A refund can't exceed `amountPaid - amountRefunded`, so the limit is what the customer paid, not the order total. Going over fails with `INVALID_INPUT`.
- The amount must be positive with at most two decimal places.
- Each successful refund is added to `amountRefunded`, and the status doesn't change.

I also added `Order.recordRefund` and updated the README. Nothing is committed.

The command only records the refund on the order; it doesn't send money back through a payment provider.