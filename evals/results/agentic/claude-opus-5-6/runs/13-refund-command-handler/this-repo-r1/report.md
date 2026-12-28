You can now refund orders by sending `RefundOrder(orderId, amount)` through the command bus. All 35 tests pass, 15 of them new. Nothing is committed yet.

**How the rules work**
- **Status:** only `SHIPPED` or `DELIVERED` orders can be refunded, and the refund doesn't change the status. Anything else fails with `INVALID_STATE`.
- **Limit:** each refund can be at most the amount paid minus what was already refunded. The order total isn't used, because a voucher can make the paid amount lower. For example, on a 100.00 order where the customer paid 80.00, after a 30.00 refund another 50.00 is accepted and 50.01 is rejected.
- **Recording:** each refund is added to `amountRefunded`. A rejected refund changes nothing.
- **Bad input:** a blank order ID, or an amount that is missing, zero, negative or has more than two decimal places, is rejected by the existing validator.

The logic is in `RefundOrderHandler.java`, with a small `addRefund` method on `Order`. I also added the command and the refund limit to the README. To check the tests, I temporarily based the limit on the order total, and two of them failed as they should.

**Choices to check**
- **Error code:** a refund over the limit returns `INVALID_INPUT`, the same as `PayOrder` does for paying too much. The message states how much can still be refunded.
- **Cancelled orders:** an order that was paid and then cancelled can't be refunded with this command, as your rules say. Support will need another way to return that money.

**Known gaps**
- **Repeated requests:** sending the same partial refund twice records it twice if it fits within the limit, because the command has no request ID to spot duplicates.
- **Simultaneous refunds:** like the other handlers, this one loads the order and then saves it without locking. If commands can run in parallel, two refunds at the same moment could overwrite each other and together exceed the limit. Preventing that needs a change in the repository.