Closed projects' time entries are now final, and saving in the entry dialog returns a 409 with: *"Project Website relaunch is closed, its time entries can no longer be changed."*

The dialog's edit wasn't the only gap. These are all blocked now:

| Way in | What happens on a closed project |
|---|---|
| Entry dialog | Add, edit, delete, and moving an entry into or out of the project get the error |
| Entry list (bulk move or delete) | The whole bulk edit is refused and nothing changes |
| CSV import | The affected rows are rejected with their line number and the reason; other rows still import |
| Nightly recurring entries | The template is skipped and listed in the report with the reason |

`java tools/RunTests.java` passes all 24 tests. With the source changes removed, 6 of the new tests fail; the seventh checks that reopening a project allows changes again. I also added the rule to the README.

Choices I made that you might want to change:
- **Invoicing still works on closed projects.** It adds the invoice number to entries, and the README says the office usually closes a project before invoicing it.
- **Adding counts as a change**, so no new hours can be booked on a closed project.
- **Unchanged CSV rows are rejected too.** If someone re-imports a file containing a closed project's entry exactly as stored, that row shows up as rejected, although it wouldn't have changed anything.

Still to check:
- **The customer's hours:** this stops further changes but doesn't restore the ones already made. I saw no change history in this code, so the correct values have to come from somewhere else, such as the invoice or a backup. To correct them, reopen the project, edit, and close it again.
- **Bulk edit error message:** the web code that calls it isn't in this repository. Check that it shows this error to the user the way the entry dialog does.