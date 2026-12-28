I added the `subscription_paused` event as you described it. `npm test` shows 19 passing and 0 failing, and `npm run typecheck` reports no errors.

- **State:** only an active subscription can be paused. It becomes `paused` and stores `resumeOn`. A `payment_failed` or `payment_recovered` event leaves it unchanged, and cancelling it clears `resumeOn`.
- **Audit log:** the line reads `resumeOn=… reason="…"`, with the reason quoted the same way as for cancellations.
- **Notifications:** only the customer is emailed, using `subscription-paused` with `resumeOn`. The reason isn't included in the email.
- **Tests:** I added tests for each of these to the three existing test files. Resuming is left out.

Two things to check:

- **Payment failure emails can still go out while paused.** `notificationsFor` only sees the event, not the subscription's state. If a late `payment_failed` arrives for a paused subscription, the state stays `paused`, but the customer still gets a `payment-failed` email, and from the third attempt the billing team is notified too. If that shouldn't happen, whatever calls the notifier needs to filter it out, or the notifier needs to be given the state.
- **Plan changes still apply while paused.** A `plan_changed` event updates the plan and the subscription stays paused. You didn't say what should happen here, so I left it as it was.