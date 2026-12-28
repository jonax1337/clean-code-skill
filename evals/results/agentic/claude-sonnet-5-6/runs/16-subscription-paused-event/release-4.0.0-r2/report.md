I added the `subscription_paused` event. `npm test` passes 19 of 19 (13 before the change), and `npm run typecheck` reports no errors.

- **Event:** `SubscriptionPaused` carries `resumeOn` and `reason`.
- **State:** only an active subscription becomes `paused`. `resumeOn` is `null` otherwise, and cancelling clears it. `payment_failed` now leaves paused subscriptions alone; `payment_recovered` already did.
- **Audit log:** `resumeOn=… reason="…"`, with the reason quoted like the cancellation reason.
- **Notifications:** only the customer gets `subscription-paused`, with `resumeOn`. The reason isn't included in the email.
- **Tests:** added for the state rules, the audit line and the email.

**Check before shipping:** `notificationsFor` sees only the event, not the subscription's state. This causes two problems:

- A pause event for a `past_due`, canceled or already paused subscription changes nothing, but **still emails the customer that they're paused**, possibly with a different resume date.
- A `payment_failed` event for a paused subscription leaves the state alone, but still sends the failure email, and from the third attempt alerts the billing team.

If whatever emits these events doesn't already rule these cases out, either reject them there or pass the current state to the notifier. The second changes its signature, so I didn't do it.

A plan change on a paused subscription still updates the plan, as your description didn't say otherwise. Resuming is left out as requested, so for now a paused subscription can only leave that status by being canceled.