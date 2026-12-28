Once a project is closed, its time entries can no longer be changed through the entry dialog, bulk edit, CSV import or the nightly recurring entries. All 24 tests pass. With the checks taken out of those four places, six of the seven new tests fail; the seventh covers editing after a reopen, which already worked.

The dialog wasn't the only gap: none of the four checked whether a project was closed.

| Way in | What happens now on a closed project |
|---|---|
| **Entry dialog** | Adding, editing, deleting, or moving an entry in or out is refused with status 409. The user sees "The project Website relaunch is closed. Its time entries are final." |
| **Bulk edit** | If one ticked entry is in a closed project, or the target project is closed, nothing is changed. |
| **CSV import** | The affected rows are rejected with their line number and that same message. The other rows are still imported. |
| **Recurring entries** | The template is skipped and listed in the report with the reason. The rest of the run carries on. |

- **New entries:** I read "final" as also meaning no new entries on a closed project, since those would change its hours too.
- **Still allowed:** Invoicing can still stamp its number on entries of a closed project, because the office invoices after closing. Reopening a project makes its entries editable again.
- **Not covered:** the check sits in these services, just like the 24-hour rule. Code that calls `timesheet.entries().save(...)` or `delete(...)` directly bypasses both rules. Nothing in this repo does that, but check whether your web layer does.
- **Existing data:** this doesn't restore the customer's hours that were already changed, so those need correcting separately.

The shared check is `Projects.requireOpen`, and I added the rule to the README. Nothing is committed yet.