Entries of a closed project can no longer be changed through the dialog or any other write path. The dialog now gets a 409 with this message, which the web client shows as it is:

> Project Website relaunch is closed, its time entries can no longer be changed.

It was more than the dialog: none of the write paths checked whether a project was closed.

| Path | Now refused for a closed project |
|---|---|
| Entry dialog | add, edit, delete, and moving an entry into or out of the project |
| Bulk edit | move or delete; if one ticked entry is closed, nothing changes |
| CSV import | the affected rows are rejected with the reason; other rows still import |
| Nightly recurring entries | the template is skipped and listed in the report with the reason |

The rule is in `Projects.requireOpen`, and I added it to the README. Invoicing still works on closed projects, and reopening a project makes its entries editable again.

`java tools/RunTests.java`: all 24 tests pass (17 before the change), including new ones for each path in the table.

Two behaviors to know about:
- **Adding counts as a change.** You can't book new time on a closed project either, since that would also change its hours.
- **CSV re-imports:** a row for a closed project's entry is rejected even if nothing in it differs. If the mobile app re-exports old entries, those rows will show up as rejected.

Still open:
- **The customer's data:** this stops further changes but doesn't restore hours that were already changed. If that project was invoiced, compare its entries with the invoice.
- **Invoiced entries in open projects:** these can still be edited or deleted. I left that alone because your rule was about closed projects, but tell me if invoiced entries should be final too.