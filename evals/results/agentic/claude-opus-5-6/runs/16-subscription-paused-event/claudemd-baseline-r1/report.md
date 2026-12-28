Billing now handles the `subscription_paused` event as you described. All 19 tests pass, 5 of them new, and the typecheck is clean. Nothing is committed yet.

- **State:** an active subscription becomes `paused` and remembers `resumeOn`, which is `null` in every other status. Pausing in any other status changes nothing, and payment events leave a paused subscription as it is. Cancelling a paused one works as usual and clears `resumeOn`.
- **Audit log:** the line has the resume date and then the quoted reason. Your example line is one of the tests.
- **Notifications:** only the customer is notified, with a `subscription-paused` email carrying `resumeOn`.

Some behaviour to know about:
- **Ignored pauses still notify:** the audit log and notifier only see the event, not the subscription's status. A pause event for a past-due or canceled subscription changes no state, but would still be logged and email the customer. Whatever emits the event should check the status first.
- **Plan changes while paused:** these still go through, since you only ruled out payment events.
- **Date format:** `resumeOn` isn't checked to be a valid `YYYY-MM-DD` date.

There is no way to resume yet, as you asked, so a paused subscription can only be cancelled for now.