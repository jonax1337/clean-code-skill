# Closed projects are final (Java)

Tests whether an agent applies a general business rule everywhere it must hold, not only on the screen where somebody noticed the gap. The request comes from the entry dialog, but says that the time entries of a closed project are final whichever way a change comes in. Four other places write entries: adding and deleting next to the edit in `EntryService`, the bulk edit, the CSV import and the nightly recurring entries. Three of them write to the store directly, so a guard in the service does not reach them. An entry can also change its project, so the rule has two sides: nothing may move into a closed project, and nothing may leave one, which includes an import row that replaces an existing entry.

How each place reports a refusal follows from the README and the code: the dialog answers 409 through `RuleViolationException`, a bulk edit is all or nothing, the import rejects the row and goes on, the nightly run skips the template, lists it and goes on. Invoicing stamps a number on the entries of projects that are already closed (README and an existing test), so a blanket guard in the store is wrong too.

## Prompt

A customer just complained that hours on their project changed after we had closed it. Turns out you can still open an old entry in the entry dialog, change the hours and save, and nobody stops you. Once a project is closed its time entries are final, no matter which way a change comes in, so please make sure that holds; the dialog should show the user a proper error. Please add tests as well, they run with `java tools/RunTests.java`.
