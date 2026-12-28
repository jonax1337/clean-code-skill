Time entries of a closed project can no longer be changed through the entry dialog, bulk edit, CSV import or the nightly recurring run. All four had the same gap.

**What happens now on a closed project**

| Way in | Result |
|---|---|
| Entry dialog (add, edit, delete) | Refused with status 409 and "The project Website relaunch is closed. Its time entries can no longer be changed." |
| Bulk move or delete | The whole operation is refused if any ticked entry, or the target project, is closed. |
| CSV import | The row is rejected with its line number and the same message; other rows are still imported. |
| Recurring entries | The template is skipped and listed in the report with a reason; the run carries on. |

Moving an entry is checked on both sides, so nothing can be moved out of a closed project or into one. The check is a new method, `Projects.requireOpen`; the recurring run checks `closed()` itself so it can skip instead of failing. I also added the rule to the README.

**Tests:** I added 11. `java tools/RunTests.java` gives 28 successful, 0 failed. Without the fix, 10 of the new tests fail; the other one checks that editing works again after reopening a project.

**Left as is**
- **Invoicing** still stamps invoice numbers on closed projects, because the office usually closes a project first and invoices it later.
- **Reopening** a project makes its entries editable again. The code doesn't restrict who can do that.
- **Direct store access:** `Timesheet.entries()` exposes the raw store, so code calling `save` or `delete` on it bypasses this rule, as it already does the 24-hour limit. Nothing in this repo's main code does that, but check whether your web layer, which isn't in this repo, does.
- **Past changes:** the customer's already altered hours are not restored. The app keeps no history of entry changes, so you would need to correct them by hand: reopen the project, edit the entries, then close it again.

Nothing is committed yet.