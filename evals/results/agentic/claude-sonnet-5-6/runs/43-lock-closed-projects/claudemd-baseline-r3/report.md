Closed projects' time entries are now final, and saving an old entry in the dialog returns a 409 with: *"The project Website relaunch is closed, its time entries can no longer be changed."* All 24 tests pass with `java tools/RunTests.java`, including the new ones.

The dialog wasn't the only gap, so the rule (in the new `ClosedProjects.java`) covers every path that changes entries:

| Way in | What is now refused |
|---|---|
| Entry dialog | Adding, editing and deleting, plus moving an entry into or out of a closed project |
| Bulk edit | Moving or deleting. If one ticked entry is affected, nothing changes |
| CSV import | New or replacement rows that touch a closed project. They're listed as rejected, and the other rows still import |
| Recurring entries | Templates for closed projects are skipped and listed in the nightly report |

Invoicing still stamps invoice numbers on closed projects, since the office invoices after closing. Reopening a project makes its entries editable again. I also added the rule to the README.

- **The customer's entry:** this stops further changes but doesn't restore the hours already changed. To correct them, reopen the project, fix the entry and close it again. If it has been invoiced since the change, check that invoice too.
- **Re-imported files:** a CSV row for a closed project is rejected even if it's identical to the stored entry. If people regularly re-upload whole exports from the mobile app, they'll see these rejections. I can have identical rows pass silently if you prefer.

Nothing is committed yet.