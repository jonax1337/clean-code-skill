I added the `RefundOrder(orderId, amount)` command. `java tools/RunTests.java` passes all 30 tests, including 10 new ones for refunds.

**How it behaves**
- Only `SHIPPED` or `DELIVERED` orders can be refunded, and the status doesn't change.
- Refunds add up in `amountRefunded`, and together they can't exceed `amountPaid` (not the order total). Refunding exactly the remaining amount is allowed.
- A refund over the limit is rejected as `INVALID_INPUT` and says how much is still refundable. Wrong status, unknown order and bad amounts are rejected the same way the other commands do it.

The logic is in `RefundOrderHandler.java`. I also added `Order.addRefund`, registered the handler in `OrderServices`, and updated the README.

**Check these with support**
- **Cancelled paid orders can't be refunded.** `CancelOrder` accepts a `PAID` order and records no refund. Under these rules, `RefundOrder` then rejects it, so the customer's payment can't be refunded through this service. If cancelling doesn't trigger a refund somewhere else, you need either an automatic refund on cancel or to allow refunds on cancelled orders.
- **It only records the refund.** No money is sent back to the customer by this code, as there is no payment integration here.

**Limits before production use**
- **Simultaneous refunds:** the handler reads, checks and saves without any locking, like the other handlers. Two refunds for the same order at the same moment could both pass the check: both would be accepted, but only one might be recorded. If commands can run in parallel, the repository needs version checks or locking.
- **Repeated commands:** sending the same refund twice counts as two refunds, as long as the total stays within the amount paid. If callers retry automatically, a refund ID would prevent double refunds.