The `subscription_paused` event now works in all three places that consume events. `npm test` shows 19 passed (13 before, 6 new), and `npm run typecheck` is clean. Nothing is committed yet.

- **State (`src/subscription.ts`)**:
  - Only an active subscription becomes `paused` and stores `resumeOn`. In any other status, including already paused, the event changes nothing.
  - Failed and recovered payments leave a paused subscription as it is.
  - Cancelling a paused subscription works as before and also clears `resumeOn`.
- **Audit log (`src/audit.ts`)**: the line has the resume date and then the reason, quoted the same way as the cancellation reason.
- **Notifications (`src/notifier.ts`)**: only the customer gets the `subscription-paused` email, with `resumeOn`.

The tests cover each of these rules, including a pause on a past-due, canceled or already paused subscription.

Some behavior to know about:

- **Emails for ignored pauses:** `notificationsFor` sees only the event, not the subscription's status. If a pause event is emitted for a past-due subscription, for example, the state stays the same but the customer still gets the pause email. Whatever emits the event should check the status first. Failed payments on a paused subscription likewise still trigger their usual emails.
- **Plan changes while paused:** these still go through, since you only ruled out payment events.
- **Date format:** `resumeOn` isn't checked against `YYYY-MM-DD`. The format is only documented on the type, like the existing timestamps.

Resuming is left out as you asked, so for now the only way out of `paused` is cancelling.