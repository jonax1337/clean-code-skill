Entries on a closed project are now final. Saving one in the entry dialog returns status 409 with: "The project Website relaunch is closed, its time entries can no longer be changed." I ran `java tools/RunTests.java` after the last edit, and all 23 tests pass (17 existing, 6 new).

The dialog wasn't the only gap, so the same rule now applies to every path:

| Path | Now refused for a closed project |
|---|---|
| Entry dialog | add, edit, delete, and moving an entry into or out of it |
| Bulk edit | move and delete; if one ticked entry is affected, nothing changes |
| CSV import | the affected rows are rejected with the reason; the other rows are still imported |
| Recurring entries | the template is skipped and listed in the report, and the run carries on |

- **Invoicing still works:** it only stamps the invoice number, and the office normally does that after closing.
- **Reopening:** reopening a project allows changes again. That's the way to make a legitimate correction.
- **Re-imported rows:** a CSV row for a closed project's entry is rejected even if nothing in it differs.
- **The customer's project:** this stops further changes but doesn't restore the hours that were already changed. Those need correcting by hand (reopen, fix, close), and if the project was already invoiced, compare the entries with the invoice.

The check sits in the services, using `Projects.requireOpen`. The entry store itself (`Timesheet.entries()`) still accepts direct `save` and `delete` calls, so any new code that changes entries needs to make the same check. I added the rule to the README. Nothing is committed.