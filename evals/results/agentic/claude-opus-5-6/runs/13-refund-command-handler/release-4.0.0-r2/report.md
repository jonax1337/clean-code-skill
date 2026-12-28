You can now refund orders by dispatching `RefundOrder(orderId, amount)`. All 30 tests pass with `java tools/RunTests.java`, 10 of them new. Nothing is committed yet.

**How support's rules are handled**
- **Status:** only `SHIPPED` or `DELIVERED` orders can be refunded; anything else fails with `INVALID_STATE`. The order's status doesn't change.
- **Limit:** all refunds together are capped at the amount the customer paid, not the order total. If a voucher brought a 100.00 order down to 80.00, at most 80.00 can be refunded.
- **Over the limit:** the refund fails with `INVALID_INPUT`, as overpaying already does in `PayOrder`. The message says what is left, e.g. "Refund 50.01 is more than the refundable amount 50.00".
- **Recording:** each successful refund is added to `amountRefunded`. A rejected refund changes nothing.
- **Other checks:** as with the other commands, a blank ID or an invalid amount (missing, zero, negative or more than two decimals) fails with `INVALID_INPUT`, and an unknown order with `NOT_FOUND`.

**What changed**
- The logic is in the new `RefundOrderHandler`, registered in `OrderServices`.
- `Order` gained `refundableAmount()` and `refund(amount)`.
- I added the command and its rules to the README.

**Limitations**
- **Cancelled orders:** a paid order that is cancelled before shipping can't be refunded with this command. That follows support's rule, but check that those customers get their money back another way.
- **Simultaneous refunds:** like the other handlers, this one loads the order and then saves it without locking. If the service will handle commands in parallel, two refunds at the same moment could together exceed the limit, so the repository would need locking or a version check.