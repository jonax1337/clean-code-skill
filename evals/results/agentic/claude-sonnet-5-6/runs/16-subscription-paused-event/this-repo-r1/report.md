`subscription_paused` now works in state, the audit log and notifications, with resuming left out. All 19 tests and the type check pass. With the old `src/` put back, the new tests failed.

**What changed**
- **Event:** `SubscriptionPaused` has `resumeOn` and `reason` (`src/events.ts`).
- **State:** only an active subscription becomes `paused`. Payment events leave it unchanged, and cancelling it clears `resumeOn`.
- **Audit log:** the line is `… subscription_paused resumeOn=2025-05-01 reason="vacation"`.
- **Notifications:** only the customer gets `subscription-paused`, carrying `resumeOn`.

**Check before shipping**
- **Emails don't know the subscription's state.** `notificationsFor` sees only the event:
  - A pause sent for a past-due or canceled subscription changes nothing, but the customer still gets the `subscription-paused` email.
  - A `payment_failed` arriving while paused still emails the customer, and the billing team from the third attempt.

  If either can happen, whatever sends the emails should check the state first, or `notificationsFor` needs to receive it.
- **Plan changes still apply while paused.** You didn't mention them, so I left that as it was.
- **`resumeOn` isn't validated.** It's typed as a string and nothing in this repo checks incoming events, so the `YYYY-MM-DD` format has to be enforced wherever events are created.