A closed project's time entries can no longer be changed through any of the app's editing routes. All 24 tests pass, including the new ones, 6 of which failed before the fix.

The problem was wider than the entry dialog. None of these routes checked whether a project was closed:

| Route | What happens now |
|---|---|
| Entry dialog: add, edit, delete, move into or out of a closed project | Status 409 with the error message |
| Bulk move or delete | The whole selection is refused if any entry or the target project is closed |
| CSV import | The affected row is rejected with its line number and the reason; other rows still import |
| Nightly recurring entries | The template is skipped and listed in the report |

The dialog shows: *"The project Website relaunch is closed, its time entries can no longer be changed."*

The check is in `Projects.requireOpen`, and I added the rule to the README. Invoicing still works on closed projects, since it only adds the invoice number. Reopening a project makes its entries editable again.

Things you might notice:
- **Unchanged data is refused too:** saving a closed entry without edits gives the same error. So does a CSV row that repeats a closed entry exactly, so a re-uploaded mobile export may list such rows as rejected.
- **Recurring templates:** a template for a closed project will show up as skipped every week until someone removes it. I found no way to remove templates in the code.
- **The customer's hours:** the fix doesn't restore anything already changed. I saw no change history in the code, so compare their project with the invoice, if there is one, or a backup.

I haven't committed the changes.