I added `RefundOrder(orderId, amount)` to the order service. `java tools/RunTests.java` passes all 31 tests, including 11 new refund tests. I didn't run the new tests without the change, since they can't compile without `RefundOrder`.

**How it follows Support's rules**
- Only `SHIPPED` or `DELIVERED` orders can be refunded. Any other status fails with `INVALID_STATE`.
- A refund can't exceed `amountPaid - amountRefunded`, so the limit is what the customer paid, not the order total. For a 100.00 order with 80.00 paid, refunding 50.00 and then 30.01 rejects the second refund and says 30.00 is still refundable.
- Each refund is added to `amountRefunded`, and the status doesn't change.
- An amount over the limit fails with `INVALID_INPUT`, as an overpayment does in `PayOrder`.

The handler is registered in `OrderServices`, and I updated the README.

**Things to check before relying on it**
- **It only records the refund.** No money is sent back, because the service has no payment integration.
- **Simultaneous refunds:** two refunds for the same order running at once could both pass the limit check. One would then overwrite the other in `amountRefunded`, so both could be paid out while only one is recorded. The other commands also read and then save without locking, and `InMemoryOrderRepository` isn't thread-safe. If commands can run in parallel, fix this in the repository (locking or a version check) before connecting real payments.
- **Retries:** sending the same partial refund twice records it twice, as long as it stays within the amount paid. If callers retry automatically, the command needs a refund ID.
- **Cancelled paid orders:** `CancelOrder` accepts `PAID` orders but records no refund, and these rules don't allow refunding them afterwards. Ask Support how those customers get their money back.