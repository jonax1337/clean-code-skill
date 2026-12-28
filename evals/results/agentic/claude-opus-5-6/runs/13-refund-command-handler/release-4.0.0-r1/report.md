I've added `RefundOrder(orderId, amount)` and registered it on the command bus. `java tools/RunTests.java` passes all 30 tests, 10 of them new.

**How it behaves**
- **Status:** only `SHIPPED` or `DELIVERED` orders can be refunded, and the status stays as it is. Any other status fails with `INVALID_STATE`.
- **Limit:** a refund can't be more than the amount paid minus what was already refunded. The limit uses the amount paid, not the order total, because a voucher can make the two differ. For example, on a 100.00 order with 80.00 paid, refunds of 30.00 and 50.00 go through, but 30.00 and 50.01 don't.
- **Over the limit:** this fails with `INVALID_INPUT`, the same code `PayOrder` uses for paying too much. The message says how much can still be refunded.
- **Other bad input:** a missing order ID, or an amount that is zero, negative or has more than two decimals, also fails with `INVALID_INPUT`. An unknown order gives `NOT_FOUND`. Rejected refunds leave the order unchanged.
- **Recording:** each refund is added to `amountRefunded` through a new `Order.addRefund`.

The logic is in `RefundOrderHandler.java`, and I added the command and the refund rule to the README.

**Good to know**
- **Only the running total is stored:** there is no history of individual refunds with dates or reasons.
- **Simultaneous refunds:** like the other handlers, this one reads the order and then saves it without a lock. If commands can run in parallel in your setup, two refunds at the same moment could together exceed the limit. Preventing that would need locking or version checks in the repository, which I left out of this change.

Nothing is committed yet.