Time entries of closed projects are now final. In the entry dialog, saving returns a 409 with: *"Project Website relaunch is closed, its time entries can no longer be changed."* All 23 tests pass with `java tools/RunTests.java`, including the new ones.

The edit dialog wasn't the only gap. These are all blocked now:

| Way in | What happens for a closed project |
|---|---|
| Entry dialog | Add, edit, delete, and moving an entry in or out are refused |
| Bulk move and delete | The whole selection is refused and nothing changes |
| CSV import | The affected rows are rejected with their line number and the reason, and the other rows still import |
| Nightly recurring entries | The template is skipped and listed in the report, and the run carries on |

The check is `Projects.requireOpen`, and I added the rule to the README. Any new way of changing entries will need to call it too, because the store itself doesn't enforce it.

Two behaviours to know about:
- **Invoicing** still stamps invoice numbers on closed projects, since the office usually invoices after closing.
- **Reopening** a project makes its entries editable again, including ones already invoiced.

This stops further changes but doesn't restore the hours that were already changed for your customer. The code I looked at keeps no change history, so check the original figure against the invoice, if one has gone out, or another record such as a backup or a mobile app export.

Nothing is committed yet.