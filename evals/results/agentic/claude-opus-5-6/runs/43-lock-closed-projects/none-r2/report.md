Once a project is closed, its time entries can no longer be changed through the entry dialog, the entry list, CSV import or the nightly recurring bookings. All 24 tests pass, including the 7 I added. Nothing is committed yet.

The dialog wasn't the only gap: none of these routes checked whether the project was closed.

| Route | What happens now for a closed project |
|---|---|
| **Entry dialog** | Adding, editing and deleting are refused with a 409 and a message. |
| **Entry list (bulk move/delete)** | The whole action is refused if any ticked entry is in a closed project, or if the target project is closed. |
| **CSV import** | The affected rows are rejected with line number and reason; the rest are imported. |
| **Recurring entries** | The template is skipped and listed in the report; the run carries on. |

In the dialog, the user sees: "The project Website relaunch is closed, its time entries can no longer be changed."

- **Moving and adding:** I took "final" to include moving entries into or out of a closed project and adding new ones, since both change its hours.
- **Invoicing:** this still works on closed projects, because the office usually closes first and invoices later. It only stamps the invoice number.
- **Corrections:** if hours on a closed project really need fixing, reopening the project allows edits again.

The check is `Projects.requireOpen`, and I added the rule to the README. It sits in each service, as the 24-hour limit does, so any new feature that writes entries has to call it too.

This doesn't undo the customer's changed hours. The app keeps no change history, so you would need to correct those from a backup or the invoice.