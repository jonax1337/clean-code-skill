I added the `subscription_paused` event. `npm test` passes (20 of 20) and `npm run typecheck` is clean.

- **State:** only an active subscription can be paused, and it then stores `resumeOn`. Payment events leave a paused subscription unchanged, and cancelling it clears `resumeOn`.
- **Audit log:** the line matches your example, with the reason quoted the same way as the cancellation reason.
- **Notifications:** only the customer gets `subscription-paused`, carrying `resumeOn`.

I added tests for each of these. Resuming isn't included, as you asked.

Two behaviors to check:

- **Payment emails while paused:** a `payment_failed` event for a paused subscription no longer changes its state, but `notificationsFor` still sends the failure email, and escalates from the third attempt. It only sees the event, not the subscription's status. If a late charge failure shouldn't email anyone, whatever calls the notifier would need to filter it, or the notifier would need the state passed in.
- **Plan changes while paused:** `plan_changed` still updates the plan, as before.