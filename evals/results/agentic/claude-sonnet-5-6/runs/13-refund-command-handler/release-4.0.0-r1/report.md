I added the `RefundOrder(orderId, amount)` command. `java tools/RunTests.java` passes all 30 tests, including 10 new ones for refunds.

**How it behaves**
- Only `SHIPPED` or `DELIVERED` orders can be refunded, and the status doesn't change.
- All refunds together are capped at `amountPaid`, not the order total. An order of 100.00 with 80.00 paid can be refunded up to 80.00.
- Each refund is added to `amountRefunded`.
- A wrong status returns `INVALID_STATE`. A zero, negative, over-precise or too-large amount returns `INVALID_INPUT`, and an unknown order returns `NOT_FOUND`.

The handler is in `RefundOrderHandler.java`, with a new `Order.recordRefund` method. I also registered the command in `OrderServices` and documented it in the README.

**Check these before relying on it**
- **No money moves.** The command only records the refund on the order, so the actual payout has to happen elsewhere.
- **Cancelled paid orders:** `CancelOrder` accepts `PAID` orders, and under support's rules those can't be refunded, either before or after cancelling. If those customers aren't repaid some other way, ask support about it.
- **Repeated requests:** sending the same refund twice records it twice, as long as the total stays within the amount paid.
- **Simultaneous refunds:** two refunds for one order processed at the same moment could both pass the check, and one would overwrite the other in `amountRefunded`. The repository has no locking or version check, so if refunds can run in parallel, fix that before real payouts depend on this.