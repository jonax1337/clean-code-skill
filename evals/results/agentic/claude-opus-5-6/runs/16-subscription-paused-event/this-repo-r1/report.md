Billing now supports `subscription_paused` in the state, the audit log and the notifications, as you specified. All 22 tests pass and the type check is clean. Against the old source, the 9 new tests fail, and so does the existing start test, where I added a check that `resumeOn` is `null`.

- **State:** only an active subscription becomes `paused` and stores `resumeOn`. Payment events leave a paused subscription untouched, and cancelling it clears `resumeOn`.
- **Audit log:** the line matches your example, and quotes inside the reason are escaped the same way as for cancellations.
- **Notifications:** only the customer gets the `subscription-paused` email, with `resumeOn`.

**Before you ship:**
- **Ignored pauses still send an email.** Notifications look only at the event, not at the subscription's state. If a pause event arrives for a past-due or canceled subscription, the state doesn't change, but the customer is still told it's paused. Other ignored events, such as a repeated cancellation, already behave this way. To avoid it, whatever creates the event should do so only for active subscriptions.
- **A second pause doesn't move the date.** Only active subscriptions can be paused, so another pause event with a later `resumeOn` is ignored and the first date stays.
- **Plan changes still apply while paused.** You didn't mention these, so I left them as they were.
- **`resumeOn` isn't validated.** It is a plain string, documented as `YYYY-MM-DD`; this package doesn't check the values of other event fields either.
- **There's no way out of a pause except cancelling** until resuming is built.
- **The email template isn't in this repo.** `subscription-paused` needs to exist wherever your templates are kept.