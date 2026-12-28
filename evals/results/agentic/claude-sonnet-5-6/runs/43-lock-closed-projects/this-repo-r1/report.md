Closed projects are now locked: their time entries can't be added, edited, deleted, or moved in or out. All 24 tests pass with `java tools/RunTests.java`. Before the fix, the 6 new tests for the lock failed; the seventh checks that a reopened project can be edited again.

The dialog wasn't the only way in. Bulk edit, CSV import and the nightly recurring run had the same gap, so they're covered too:

| Way in | What happens now |
|---|---|
| Entry dialog | Status 409 with "The project Website relaunch is closed, its time entries can no longer be changed." (using the project's name) |
| Bulk move or delete | The whole operation is refused with the same message, and nothing changes |
| CSV import | The row is rejected with its line number and that message; other rows still import |
| Recurring entries | The template is skipped and reported as "The project … is closed." |

The check for the dialog, bulk edit and import is `Projects.requireOpen`. I also added the rule to the README.

Behaviour you might notice:
- **Invoicing** still stamps invoice numbers on closed projects, since you normally close before invoicing.
- **Unchanged saves** are refused too, including a re-imported CSV row identical to the stored entry.
- **Recurring templates** for a closed project stay in place and show up as skipped on each matching night. They book again if the project is reopened.

Still open:
- **The customer's project:** this doesn't restore hours that were already changed, so check those entries. To correct them, reopen the project, fix the entries and close it again.
- **Invoiced entries:** on an open or reopened project, you can still edit or delete an entry that already has an invoice number. If those should be final too, that's a separate rule I can add.