I added the `RefundOrder(orderId, amount)` command. I ran `java tools/RunTests.java` after the last edit, and all 29 tests passed, including 9 new refund tests.

**How it follows Support's rules**
- Only `SHIPPED` or `DELIVERED` orders can be refunded; any other status gives `INVALID_STATE`.
- Partial refunds add up in `amountRefunded`, capped at `amountPaid` rather than the order total. An order of 100.00 paid with 80.00 can be refunded at most 80.00.
- Going over the cap gives `INVALID_INPUT`, as overpaying does in `PayOrder`, and nothing is recorded.
- The order status doesn't change.

The new logic is in `RefundOrderHandler.java`. I also added `Order.recordRefund`, registered the handler in `OrderServices`, and updated the README.

**Worth checking with Support**
- **Cancelled paid orders:** `CancelOrder` accepts `PAID` orders, but under these rules they can't be refunded afterwards. Unless that money is returned some other way, the customer has paid for a cancelled order with no refund path in this service.
- **Repeated requests:** if the same refund is sent twice, it is recorded twice, as long as the total stays within the amount paid. If callers retry automatically, a refund ID would prevent that.

The command only records the refund on the order; it doesn't send any money back through a payment provider.