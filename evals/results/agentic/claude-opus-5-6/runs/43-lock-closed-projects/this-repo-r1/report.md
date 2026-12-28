Once a project is closed, its time entries can no longer be changed through the dialog, bulk edit, CSV import or the nightly run. The dialog wasn't the only gap: none of these checked whether the project was closed.

**What happens now on a closed project**
- **Entry dialog:** adding, editing, deleting, and moving an entry in or out are all refused. The user sees (status 409): "The project Website relaunch is closed. Its time entries can no longer be changed."
- **Bulk edit:** if one ticked entry belongs to a closed project, or the target project is closed, nothing is moved or deleted.
- **CSV import:** affected rows are rejected with their line number and the same message. The other rows are still imported.
- **Recurring entries:** the template is skipped and listed in the report as "The project … is closed." The rest are still booked.

The check is one new method, `Projects.requireOpen`. The nightly run tests for a closed project itself, because it reports skips instead of throwing. I also added the rule to the README.

**Tests:** I added 12. All 29 tests pass with `java tools/RunTests.java`. Without the fix, 11 of the new ones fail; the 12th confirms that editing works again after reopening, so it passes either way.

**How I read "final"**
- New entries on a closed project are refused too, since they would also change its hours.
- Invoicing still works on closed projects, because the office closes first and invoices later. It only adds the invoice number.
- Reopening a project makes its entries editable again.

**Left alone**
- This doesn't repair hours that were already changed. The app keeps no change history, so the customer's original figures would have to come from a backup or the invoice.
- `Timesheet.entries()` gives callers direct access to the entry store, which checks no rules, including the 24-hour limit. Nothing in this repo saves that way, but check that the web layer doesn't either.
- Entering zero or negative minutes in the dialog throws an error that `EntryController` doesn't catch, so the user gets no proper message. That problem was there before.

Nothing is committed yet.