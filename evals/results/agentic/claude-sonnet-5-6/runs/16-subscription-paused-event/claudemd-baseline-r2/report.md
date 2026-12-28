`subscription_paused` is in and behaves as you described. After the last edit, `npm test` passed all 19 tests and `npm run typecheck` reported no errors.

- **Event:** it carries `resumeOn` and `reason` (`src/events.ts`).
- **State:** only an active subscription becomes `paused` and stores `resumeOn`. A failed or recovered payment leaves a paused subscription unchanged, and cancelling it clears `resumeOn`.
- **Audit log:** the line matches your example format.
- **Notifications:** only the customer gets `subscription-paused`, with `resumeOn`.

I added tests for each of these. Resuming isn't included.

**One gap to check before release:** `notificationsFor` sees only the event, not the subscription's state.
- A pause sent for a past-due, canceled or already paused subscription changes nothing, but the customer still gets an email saying billing resumes on that date.
- A `payment_failed` event arriving during a pause likewise leaves the state alone but still sends the payment emails.

If whatever emits these events doesn't already rule those cases out, the sender needs to check the state before emailing. I didn't change that, since it affects how notifications work for every event.

Plan changes still apply to a paused subscription, because you didn't ask for them to be blocked.