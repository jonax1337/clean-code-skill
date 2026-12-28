# timesheet

Backend of the time tracking tool. People book time entries on projects, and the office invoices them.

`Timesheet` wires everything together; the web layer and the nightly scheduler only talk to the objects it hands out.

## What it does

- **Entry dialog** (`EntryController`, `EntryService`): add, edit and delete one entry. Editing can also move the
  entry to another project.
- **Entry list** (`BulkEditService`): move or delete all ticked entries at once. A bulk edit is all or nothing: if
  one of the entries cannot be edited, none is.
- **CSV import** (`CsvImporter`): takes the files the mobile app exports, `id;project;person;date;minutes;note`. A
  row without an id adds an entry, a row with an id replaces that entry. A row that cannot be imported is rejected
  with its line number and a reason; the other rows are still imported.
- **Recurring entries** (`RecurringEntries`): the scheduler calls `runFor(date)` every night to book the weekly
  templates. Nobody is watching, so a template that cannot be booked is skipped and listed in the report with a
  reason, and the run carries on.
- **Invoicing** (`Invoicing`): stamps an invoice number on the entries of a project. The office usually closes a
  project first and invoices it a few days later.

## Rules

- Nobody books more than 24 hours on one day (`DailyLimit`).
- The time entries of a closed project are final (`Projects.requireOpen`): none is added, edited, deleted or moved in
  or out until the project is reopened. Invoicing still stamps its number on them.

An operation that would break a rule throws `RuleViolationException` and changes nothing. The controller answers it
with status 409 and the exception's message, which the web client shows to the user as it is. Unknown ids are a
`NotFoundException` and status 404.

## Running the tests

The project has no build tool. Put the JUnit 5 console launcher at `lib/junit-platform-console-standalone.jar`,
then run

    java tools/RunTests.java

It compiles everything under `src/` into `build/` and runs every test.
