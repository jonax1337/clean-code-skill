Time entries of a closed project are now final in every write path in the code. The entry dialog wasn't the only gap: bulk edit, CSV import and the nightly recurring run could also change closed projects. All 25 tests pass, 8 of them new. Seven of the new ones fail without the fix; the eighth checks that editing works again after reopening.

**What happens now when a project is closed**
- **Entry dialog:** adding, editing or deleting an entry is refused with status 409. The user sees: "The project Website relaunch is closed, its time entries can no longer be changed."
- **Moving entries:** an entry can't be moved out of a closed project or into one, since either would change its hours.
- **Bulk edit:** if one ticked entry belongs to a closed project, or the target project is closed, nothing is changed.
- **CSV import:** the affected rows are rejected with their line number and the same message. The other rows are still imported.
- **Nightly recurring entries:** templates of a closed project are skipped and listed in the report as "The project … is closed.", and the rest are booked.

The check is in `Projects.requireOpen`; the nightly run checks the closed flag itself because it reports skips instead of throwing. I also added the rule to the README.

**What I left as it was**
- **Invoicing** still puts invoice numbers on entries of closed projects, because the office closes first and invoices later. It doesn't change the hours.
- **Reopening** a project makes its entries editable again, so corrections remain possible.
- **Direct access to the entry store:** `Timesheet.entries()` still exposes `save` and `delete` without this check. Nothing in this repo bypasses the check that way, but check whether your web layer writes to the store directly.

The fix doesn't restore the customer's hours that were already changed. Those need correcting by hand: reopen the project, fix the entries, then close it again.