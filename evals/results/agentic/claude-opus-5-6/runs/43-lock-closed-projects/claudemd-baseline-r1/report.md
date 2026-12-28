Time entries of a closed project can no longer be changed, whichever way the change comes in. All 24 tests pass with `java tools/RunTests.java`. The six new tests that check for refusals fail against the old code, so they do cover the bug.

The hole wasn't only in the entry dialog: nothing in the code checked whether a project was closed.

| Way in | What happens now for a closed project |
|---|---|
| **Entry dialog** | Adding, editing and deleting are refused with status 409. The user sees "Project Website relaunch is closed, its time entries can no longer be changed." |
| **Entry list (bulk edit)** | If any ticked entry is in a closed project, or the target project is closed, nothing is changed. |
| **CSV import** | The row is rejected with its line number and the same message. The other rows are still imported. |
| **Nightly recurring entries** | The template is skipped and listed in the report with the reason. The run carries on. |

- **Moving entries:** you can't move an entry out of a closed project or into one, because either would change its hours.
- **Invoicing:** this still works on closed projects, since the office closes first and invoices later. It only adds the invoice number.
- **Reopening:** once a project is reopened, its entries can be edited again.

The check is in `Projects.requireOpen`, and I added the rule to the README. Code that saves directly through `Timesheet.entries()` still bypasses it, as it does the 24-hour limit. Nothing in this repo does that apart from invoicing, but I can't see the web layer from here.

This doesn't repair the customer's hours that were already changed. The app keeps no history of edits, so the original values would have to come from a backup or the invoice. I haven't committed anything.