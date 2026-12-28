Once a project is closed, its time entries can no longer be changed through any of the services. All 24 tests pass, 7 of them new. Nothing is committed yet.

The dialog wasn't the only gap: bulk edit, CSV import and the nightly recurring run didn't check for closed projects either. For a closed project, each one now behaves like this:

| Where | What happens |
|---|---|
| **Entry dialog** | Adding, editing and deleting are refused with a 409, and the user sees "Project Website relaunch is closed, its time entries can no longer be changed." |
| **Bulk edit** | If any ticked entry belongs to a closed project, or the target project is closed, nothing is moved or deleted. |
| **CSV import** | The affected row is rejected with its line number and the same message. The other rows are still imported. |
| **Recurring entries** | The template is skipped and listed in the report as "Project … is closed." The run carries on. |

- **Adding and moving:** I took "final" to cover new entries and moves into or out of a closed project too, since those also change its hours.
- **Invoicing:** This still works on closed projects, because the office usually invoices after closing. It only adds the invoice number.
- **Corrections:** To fix an entry in a closed project, reopen the project first. A test covers this.

The check is `Projects.requireOpen`, and I added the rule to the README. It sits in the services rather than in `TimeEntryStore`, so code that calls `timesheet.entries().save(...)` or `delete(...)` directly would still bypass it. Nothing in this repo does that, but check that your web layer doesn't either.

The customer's changed hours are not restored by this; you'll need to correct those yourself.