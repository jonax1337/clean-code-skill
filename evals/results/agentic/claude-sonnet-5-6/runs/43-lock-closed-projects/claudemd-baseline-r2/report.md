Time entries of closed projects are now final. In the entry dialog, saving returns status 409 with: "Project Website relaunch is closed, its time entries can no longer be changed." (with the project's own name). All 23 tests pass with `java tools/RunTests.java`, including new ones for each path below.

The problem was wider than the dialog, since nothing checked for closed projects at all:

| Way in | What happens now |
|---|---|
| Entry dialog | Adding, editing, deleting, and moving an entry into or out of a closed project are refused. |
| Bulk move and delete | If any ticked entry or the target project is closed, nothing is changed. |
| CSV import | Affected rows are rejected with line number and reason; the other rows are still imported. |
| Nightly recurring entries | Templates for closed projects are skipped and listed in the report. |

- **Invoicing** still stamps invoice numbers on closed projects, because the office normally invoices after closing.
- **Reopening** a project makes its entries editable again.
- **CSV re-imports:** a row that points at a closed project is rejected even if nothing in it differs. If the mobile app re-sends old entries, you'll see these rejections.
- **Future features:** the check is called by each path rather than built into the entry store, so any new way of changing entries has to call `Projects.requireOpen` too. I added the rule to the README.

This stops further changes but doesn't undo earlier ones, including the hours your customer complained about. The code I read keeps no change history, so the original values would have to come from a backup, an invoice or an export, if you have one. It's also worth checking whether other closed projects were changed the same way.