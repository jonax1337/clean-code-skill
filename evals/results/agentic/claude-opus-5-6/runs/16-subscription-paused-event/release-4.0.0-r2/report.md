Customers' subscriptions can now be paused through the new `subscription_paused` event. After the last edit, `npm test` passes (21 tests, 6 of them new state tests plus one each for audit and notifications), and `npm run typecheck` is clean. Nothing is committed yet.

- **State:** an active subscription becomes `paused` and remembers `resumeOn`, which is `null` in every other status. In any other status the event changes nothing, so pausing a second time doesn't move the resume date. Payment events leave a paused subscription as it is, and cancelling one clears `resumeOn`.
- **Audit log:** the line has the resume date and then the quoted reason, as in your example. Quotes inside the reason are escaped the same way as for cancellations.
- **Notifications:** only the customer is emailed, with the `subscription-paused` template carrying `resumeOn`.

**Things to know:**
- **Ignored pauses still send an email:** `notificationsFor` and the audit log only see the event, not the subscription's state. A pause event for a past-due subscription, for example, changes nothing but still produces the `subscription-paused` email and an audit line. Whatever emits the event should therefore only do so for active subscriptions.
- **Plan changes while paused:** these still switch the plan, since you only excluded payment events.
- **Date format:** `resumeOn` isn't checked to be a valid `YYYY-MM-DD` date. The other event fields aren't validated here either.
- **Email template:** this repo only refers to templates by name, so `subscription-paused` has to exist wherever your emails are rendered.

As you asked, there is no resume handling, so for now the only way out of `paused` is cancelling.