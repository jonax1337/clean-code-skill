Active subscriptions can now be paused with a `subscription_paused` event, and state, audit log and notifications all behave as you described. All 22 tests and the type check pass. With my `src` changes taken out, every new test fails.

- **State:** only an active subscription can be paused. The case that needed an extra guard was `payment_failed`, which would otherwise have turned a paused subscription into `past_due`. Cancelling clears `resumeOn`.
- **Audit log and email:** the log line matches your example, with the reason quoted like the cancellation reason. Only the customer gets the `subscription-paused` email, and it carries only `resumeOn`, not the reason.
- **Tests:** they cover pausing from every status, both payment events while paused, cancelling while paused, the audit line and the email.

Some behaviour to know about:

- **Ignored events still send email:** `notificationsFor` sees only the event, not the subscription's state. A pause that changes nothing, such as one on a `past_due` subscription, still sends the "paused" email if the event is passed to it. The same goes for a `payment_failed` during a pause. Existing events already work this way, so whatever emits or dispatches them has to filter these out.
- **Pausing twice:** the first `resumeOn` stays, because a paused subscription isn't active.
- **Plan changes while paused:** these still go through, since you didn't mention them.
- **Date format:** `resumeOn` isn't checked against `YYYY-MM-DD`. No other event field is validated here either.

The `subscription-paused` email template isn't in this repo, so it needs to exist wherever the emails are rendered.