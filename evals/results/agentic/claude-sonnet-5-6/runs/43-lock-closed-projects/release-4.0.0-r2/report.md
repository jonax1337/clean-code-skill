Closed projects' time entries are now final: the entry dialog refuses the change with a 409 and shows this message:

> The project Website relaunch is closed. Its time entries can no longer be changed.

The dialog wasn't the only gap, so the same rule now applies everywhere entries can be changed:

| Way in | What happens now |
|---|---|
| Entry dialog | Add, edit, delete, and moving an entry into or out of a closed project are refused |
| Bulk move and delete | If any entry or the target is closed, nothing is changed |
| CSV import | The row is rejected with that message, and the other rows are still imported |
| Nightly recurring entries | The template is skipped and listed in the report with that message |

The check is in one place, `Projects.requireOpen`, and I added the rule to the README. Reopening a project makes its entries editable again.

The new tests are in `ClosedProjectTest.java`. Before the fix, 10 of them failed; now `java tools/RunTests.java` passes all 28 tests.

Things to know:
- **Invoicing** still stamps invoice numbers on closed projects, since the office usually invoices after closing.
- **CSV re-imports:** a row with the id of an entry in a closed project is rejected even if nothing in it differs. If the mobile app re-exports old entries, people will see those rejections.
- **The customer's hours:** this stops further changes but doesn't restore values already changed. The code I read keeps no edit history, so check the correct hours against the invoice, an old export or a backup.