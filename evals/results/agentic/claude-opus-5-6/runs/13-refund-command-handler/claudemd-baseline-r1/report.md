I added `RefundOrder(orderId, amount)` and registered it on the command bus. All 30 tests pass, including 10 new ones for refunds. Nothing is committed yet.

**How it behaves**
- **Status:** only `SHIPPED` or `DELIVERED` orders can be refunded; any other status fails with `INVALID_STATE`. A refund leaves the status unchanged.
- **Limit:** each refund is added to `amountRefunded`, and the sum can't go above `amountPaid`. The limit is what the customer paid, not the order total, so an order with a voucher can't be over-refunded.
- **Bad input:** a blank order ID, or an amount that is missing, zero, negative or has more than two decimals, fails with `INVALID_INPUT`. An unknown order fails with `NOT_FOUND`.
- **Rejected refunds:** these leave the order untouched.

Refunding too much returns `INVALID_INPUT`, the same code `PayOrder` uses for overpayment. The message says how much can still be refunded.

The command only records the refund on the order; it doesn't send any money back, as this service has no payment integration.

The logic is in `RefundOrderHandler.java`, with a small `addRefund` method on `Order`. I also added the command and the refund limit to the README.