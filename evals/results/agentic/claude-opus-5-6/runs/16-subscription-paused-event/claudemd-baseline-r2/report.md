Billing now handles the `subscription_paused` event in state, audit log and notifications. All 19 tests pass (6 of them new), and the typecheck is clean. Nothing is committed.

- **State:** an active subscription becomes `paused` and remembers `resumeOn`. In any other status, including already paused, the event changes nothing. Failed and recovered payments leave a paused subscription as it is, and cancelling it clears `resumeOn`.
- **Audit log:** the line matches your example, with the reason quoted the same way as the cancellation reason.
- **Notifications:** only the customer is emailed, using the `subscription-paused` template with `resumeOn`. The reason is not included in the email data.

**Things to know:**
- **Plan changes while paused:** these still switch the plan, since you didn't ask for them to be blocked.
- **Ignored pauses:** the audit and notification code only sees the event, not the subscription's status. If a pause event is sent for a subscription that isn't active, it is still logged and the customer still gets the email. Whatever sends the event should check the status first.
- **Date format:** `resumeOn` is a plain string and isn't checked for being a valid `YYYY-MM-DD` date.
- **Email template:** this repo only refers to templates by name, so `subscription-paused` has to exist wherever your emails are rendered.