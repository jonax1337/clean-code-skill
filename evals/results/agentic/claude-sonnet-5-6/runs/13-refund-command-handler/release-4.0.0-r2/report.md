I added the `RefundOrder(orderId, amount)` command. `java tools/RunTests.java` ran 30 tests, all passing, including 10 new ones for refunds.

**How it behaves**
- Only `SHIPPED` or `DELIVERED` orders can be refunded; any other status fails with `INVALID_STATE`.
- All refunds together are capped at `amountPaid`, not the order total, so a voucher-covered part is never refunded. Going over fails with `INVALID_INPUT`, and the message says how much is still refundable.
- A successful refund adds to `amountRefunded` and leaves the status unchanged.
- Blank IDs, unknown orders and invalid amounts (zero, negative, more than two decimals) are rejected the same way other commands reject them.

The new logic is in `RefundOrderHandler`, with a `recordRefund` method on `Order`. I also registered the handler in `OrderServices` and added the command to the README.

**Check before relying on it**
- **No money is moved.** The command only records the refund on the order. If something else has to pay the customer back, that still needs to be connected.
- **Simultaneous refunds could exceed the cap.** Two refunds for the same order processed at the same moment could both read the old `amountRefunded` and both pass the check. One save would then overwrite the other, so the record would show only one of them. If commands can run in parallel, the repository needs locking or a version check before this pays out real money.
- **Cancelled orders can't be refunded.** A `PAID` order can be cancelled, and under support's rules there is then no way to refund what the customer paid. Ask support whether that's handled elsewhere.