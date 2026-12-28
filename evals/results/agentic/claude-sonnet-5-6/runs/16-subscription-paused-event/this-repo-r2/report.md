Subscriptions can now be paused with the new `subscription_paused` event. `npm test` passes (19 of 19) and `npm run typecheck` is clean. With the source changes stashed, the new tests failed.

- **State:** only an active subscription becomes `paused` and stores `resumeOn`. Payment failures and recoveries leave a paused subscription untouched. Cancelling it clears `resumeOn`.
- **Audit log:** the line is `resumeOn=… reason="…"`, with the reason quoted like the cancellation reason.
- **Email:** only the customer gets `subscription-paused`, carrying `resumeOn`.

Things to check:

- **Emails for ignored events:** the notifier sees only the event, not the subscription's state. A pause event for a past-due, canceled or already paused subscription changes nothing, but **still emails the customer "paused"**. A `payment_failed` event for a paused subscription likewise still sends its emails. If that can happen, whatever emits these events should filter them out, or the notifier needs to receive the state.
- **Plan changes while paused:** these still apply, and the subscription stays paused. You didn't mention them, so I left that behavior as it was.
- **`resumeOn` format:** nothing checks that it is a real `YYYY-MM-DD` date. The code doesn't validate other event fields either, so this belongs wherever events enter the system.

As you asked, I left resuming out, so for now a paused subscription can only be canceled.