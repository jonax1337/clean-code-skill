You can now refund orders by sending `RefundOrder(orderId, amount)` through the command bus. All 31 tests pass, 11 of them new. Nothing is committed yet.

**Rules**
- **Status:** only `SHIPPED` or `DELIVERED` orders can be refunded. Any other status fails with `INVALID_STATE`. A refund never changes the status.
- **Limit:** all refunds together can't exceed `amountPaid`, not the order total. If a customer paid 80.00 on a 100.00 order and already got 30.00 back, 50.00 is still allowed and 50.01 is rejected.
- **Recording:** each refund is added to the order's `amountRefunded`. A rejected refund leaves it unchanged.

The logic is in `RefundOrderHandler.java`, built like the existing handlers, and I added the command and its rules to the README. To check that the tests protect the limit, I temporarily based it on the order total, and two tests failed as they should.

**Choices the request left open**
- Refunding too much fails with `INVALID_INPUT`, as overpaying does in `PayOrder`. The message says how much can still be refunded.
- The amount must be greater than zero with at most two decimal places, like other amounts in the service.

**Things to know**
- **Paid orders that get cancelled can't be refunded:** `CancelOrder` accepts paid orders, but under support's rules those can't be refunded afterwards. Is that money returned some other way?
- **Repeated requests:** the command has no refund ID, so sending the same partial refund twice records it twice, up to the amount paid.
- **Simultaneous refunds:** `OrderRepository` has no locking or version check, so two refunds at the same moment could overwrite each other and get past the limit. The other commands have the same weakness, but it matters more here because money is involved.