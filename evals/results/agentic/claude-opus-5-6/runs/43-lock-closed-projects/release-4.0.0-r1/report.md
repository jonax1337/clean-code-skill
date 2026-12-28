Once a project is closed, its time entries can no longer be added, edited, deleted, or moved in or out through any of the ways the app changes entries. All 26 tests pass, 9 of them new. Eight of the new ones fail without the fix; the ninth checks that reopening a project makes its entries editable again.

| Where the change comes from | What happens now if the project is closed |
|---|---|
| **Entry dialog** | The user gets a 409 with "The project Website relaunch is closed. Its time entries can no longer be changed." |
| **Bulk move/delete** | The whole edit is refused if any ticked entry, or the target project, is closed. |
| **CSV import** | The row is rejected with its line number and that same message; the other rows are still imported. |
| **Nightly recurring entries** | The template is skipped and listed in the report as "The project … is closed."; the run carries on. |

Edits and moves check both the project the entry is in now and the one it would go to. The check is in one new method, `Projects.requireOpen`, except for the nightly run, which checks the project's status itself so it can report a skip. I also added the rule to the README.

**What I left alone**
- **Invoicing:** it still stamps invoice numbers on closed projects, because the README says you usually close first and invoice later. It doesn't change hours.
- **Reopening:** `Projects.reopen` still makes entries editable again, even ones already invoiced.
- **Direct store access:** `Timesheet.entries()` hands out the raw entry store, whose `save` and `delete` check no rules, including the 24-hour limit. Nothing in this repo changes entries that way, but check that your web layer doesn't either.
- **The customer's data:** this doesn't restore hours that were already changed. You'd need to correct those by reopening the project, fixing the entries and closing it again.