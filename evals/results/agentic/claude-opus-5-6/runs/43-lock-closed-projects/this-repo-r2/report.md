Time entries of a closed project can no longer be changed through the entry dialog, the entry list, the CSV import or the recurring entries. All four had the gap, not just the dialog.

**What happens now when the project is closed**
- **Entry dialog:** adding, editing, deleting, and moving an entry in or out are all refused. The user sees status 409 with "The project Website relaunch is closed. Its time entries are final."
- **Entry list:** if one ticked entry belongs to a closed project, or the move target is closed, nothing is changed.
- **CSV import:** the affected row is rejected with its line number and the same message. The other rows are still imported.
- **Recurring entries:** the template is skipped and listed in the nightly report as "The project … is closed." The rest of the run carries on.

The check is in one new method, `Projects.requireOpen`; the nightly run does its own check because it reports instead of failing. I also added the rule to the README.

**Tests:** I added 15 tests, and all 32 pass with `java tools/RunTests.java`. Without the fix, 14 of the new ones fail. The other one checks that entries can be edited again after reopening, which already worked.

**Choices I made**
- "Final" also covers adding new entries, since that changes the project's hours too.
- Invoicing still works on closed projects, because the office closes first and invoices later. It only stamps the invoice number.
- Reopening a project makes its entries editable again.
- A recurring template can still be created for a closed project, but nothing is booked while it stays closed.

**Things I noticed but left alone**
- `Timesheet.entries()` gives the web layer direct access to the store, whose `save` and `delete` check no rules, including the 24-hour limit. I can't see the web layer from here, so please check that it only reads from it.
- Entering 0 or negative minutes in the dialog throws an `IllegalArgumentException` that the controller doesn't turn into a proper error.
- Hours that were already changed after closing are not restored. The customer's project needs correcting by hand: reopen it, fix the hours, then close it again.