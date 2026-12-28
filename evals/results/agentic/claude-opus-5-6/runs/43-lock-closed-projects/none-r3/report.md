Once a project is closed, its time entries can no longer be changed through any of the app's features. The entry dialog wasn't the only gap: bulk edit, CSV import and the nightly recurring bookings didn't check for closed projects either. All 25 tests pass, 8 of them new. Nothing is committed yet.

For a closed project, adding, editing and deleting are now blocked, and so is moving entries in or out:

- **Entry dialog:** the request is refused with status 409, and the user sees "The project Website relaunch is closed, its time entries can no longer be changed."
- **Bulk move and delete:** if any ticked entry belongs to a closed project, or the target project is closed, nothing is changed.
- **CSV import:** affected rows are rejected with their line number and that same message, and the other rows are still imported.
- **Recurring entries:** templates for a closed project are skipped and listed in the nightly report, and the rest are booked.

**Still allowed:**
- Invoicing still works on closed projects, since the office usually closes first and invoices later. It only adds the invoice number.
- Reopening a project makes its entries editable again.

The check itself is `Projects.requireOpen`, and I added the rule to the README.

**Worth knowing:**
- **Late mobile exports:** hours that arrive by CSV after a project is closed are now rejected. Someone has to reopen the project to book them.
- **Direct saves:** the check sits in the services, like the 24-hour limit. Code that saves straight to `Timesheet.entries()` would bypass it. Nothing in this repo does that, but I can't see your web layer, so check it there.
- **The customer's project:** this doesn't restore the hours that were already changed. The app keeps no edit history, so you'd have to correct them from a backup or the invoice.