Closed projects' time entries are now final through every entry path in this code, and the edit dialog shows an error (status 409): "Project web is closed, its time entries can no longer be changed." `java tools/RunTests.java` passes 24 of 24. There were 17 before, and six of the seven new tests failed before the fix (the seventh checks that reopening allows edits again).

The dialog wasn't the only gap:

| Way in | What is now refused for a closed project |
|---|---|
| Entry dialog | adding, editing and deleting, including moving an entry into or out of the project |
| Bulk move and delete | the whole selection, if any entry or the move target is on a closed project |
| CSV import | the affected rows, with line number and reason; other rows still import |
| Nightly recurring entries | the template is skipped and listed in the report; the run carries on |

The rule itself is in `Projects.requireOpen`, and I added it to the README. Invoicing still puts invoice numbers on closed projects, since the office normally closes a project before invoicing it.

Two things to know:
- **The customer's hours are still wrong.** This stops further changes but doesn't restore anything. To correct them, reopen the project, fix the entry and close it again. If it was already invoiced, check the invoice too.
- **CSV re-imports:** a row for an entry on a closed project is rejected even if nothing in it differs. If the mobile app exports old entries again, those rows will show up as rejected, although no data is affected.

The changes are not committed.