Time entries on closed projects are now final, and saving such a change in the entry dialog shows an error (status 409): *"The project Website relaunch is closed, its time entries can no longer be changed."* All 24 tests pass, including the new ones. Nothing is committed yet.

The dialog wasn't the only way in, so the new rule (`ClosedProjects.java`) covers all of these:

| Way in | What happens for a closed project |
|---|---|
| Entry dialog | Adding, editing, deleting, and moving an entry into or out of the project are refused |
| Entry list (bulk edit) | If any ticked entry or the target project is closed, nothing is changed |
| CSV import | The affected rows are rejected with the reason, and the other rows are still imported |
| Nightly recurring entries | The template is skipped and listed in the report |

I also added the rule to the README.

**Behaviour to expect**
- **Invoicing still works on closed projects.** It only adds the invoice number, and the office normally invoices after closing.
- **New entries are blocked too**, since adding one also changes the project's hours.
- **Corrections need a reopen:** reopen the project, fix the entry, then close it again.
- **Repeat notices:** a re-imported CSV row for a closed project is rejected even if nothing in it differs. A recurring template for a closed project will show up as skipped each week until someone removes it.

**The customer's project:** this stops further changes but doesn't restore the hours that already changed. I saw no change history in the code, so check the correct figure against the invoice or another record, then fix it by reopening the project.