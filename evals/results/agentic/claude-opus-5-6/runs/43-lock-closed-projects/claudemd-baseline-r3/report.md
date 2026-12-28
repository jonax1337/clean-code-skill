Once a project is closed, its time entries can no longer be changed through any of the paths that edit them. All 24 tests pass. Of the 7 I added, 6 fail against the old code; the other checks that reopening still works.

The dialog wasn't the only gap: bulk edit, CSV import and the nightly recurring run didn't check for a closed project either.

| Path | What happens now for a closed project |
|---|---|
| **Entry dialog** | Add, edit and delete are refused with status 409. The user sees "Project Website relaunch is closed. Its time entries can no longer be changed." |
| **Bulk move and delete** | If any ticked entry is in a closed project, or the target project is closed, nothing is changed. |
| **CSV import** | The affected row is rejected with its line number and the same message; other rows are still imported. |
| **Recurring entries** | The template is skipped and listed in the report as "Project … is closed."; the rest are booked. |

- **Moving entries:** you can't move an entry out of a closed project or into one, since either would change its hours.
- **New entries:** I read "final" as covering additions too, so nobody can book new time on a closed project.
- **Still allowed:** closed projects can still be invoiced, as the README describes. Reopening a project allows changes again.

The shared check is `Projects.requireOpen`, and I added the rule to the README. `TimeEntryStore` itself doesn't enforce it because invoicing has to save through it, so any new feature that writes entries needs to call the check too.

This doesn't restore the customer's hours that were already changed, and the app keeps no change history to recover them from. Nothing is committed yet.