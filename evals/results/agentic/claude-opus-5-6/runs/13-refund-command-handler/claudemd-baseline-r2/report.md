You can now refund orders with `RefundOrder(orderId, amount)`, sent through the command bus like the other commands. The full test suite passes (27 tests, 7 of them new). Nothing is committed yet.

- **Which orders:** only `SHIPPED` or `DELIVERED` orders can be refunded. Any other status fails with `INVALID_STATE`.
- **Limit:** partial refunds add up, and together they can't exceed what the customer actually paid. If a voucher covered part of a 100.00 order and the customer paid 80.00, the limit is 80.00. Going over it fails with `INVALID_INPUT`, the same code `PayOrder` uses for overpayment.
- **Recording:** each refund is added to `amountRefunded` and saved, and the order's status doesn't change.
- **Bad input:** a blank order ID, or an amount that is missing, zero, negative or has more than two decimals, fails with `INVALID_INPUT`. An unknown order fails with `NOT_FOUND`.

The logic is in `RefundOrderHandler.java`, with a small `refund` method on `Order`. I also added the command and its rules to the README.

`CancelOrder` still accepts paid orders, and under support's rules a cancelled order can't be refunded. A customer who paid and then cancelled before shipping therefore can't get their money back through this command. Check with support whether that case is handled elsewhere.