# pillbox

Reminds pet owners to give their animals the medicine a vet prescribed. Clinics in several countries enter the
courses; a scheduler calls `ReminderService.tick` once a minute, which sends whatever is due.

## Courses

A course runs from its first to its last day, both included, and follows one of two schedules:

| Schedule     | Meaning                                                                               |
|--------------|---------------------------------------------------------------------------------------|
| `DailyAt`    | A time of day, every day or every few days: "08:00, every 2 days"                     |
| `EveryHours` | A first dose, then a fixed number of hours between doses: "from 06:00, every 8 hours" |

Times of day and dates are always the owner's, in the time zone stored with the owner. On the night the clocks
change, a time of day that is skipped means the moment the clocks move forward, and one that happens twice means the
first of the two (see `WallClock`).

`EveryHours` is for medicines whose level in the blood matters, such as antibiotics and insulin. The hours between two
doses are real hours, whatever the clock on the wall does in the meantime.

## Reminders

- **Dose**: one for every dose. When a dose reminder is sent, the next one is queued.
- **Snooze**: the owner can ask for a dose reminder again, 30 minutes later. This does not move the following doses.
- **Refill**: sent at 10:00, three days before the last day of the course, so there is time to visit the clinic.
  Courses too short for that have none.

## The queue file

Pending reminders are written to a file on shutdown and read back on start, so a deployment does not lose any. There
is one reminder per line, with the course id, the kind and the moment it is due in UTC:

    c-17 DOSE 2025-01-14T07:00:00Z

## Running the tests

The project needs Java 21 and has no build tool. Put the JUnit 5 console launcher at
`lib/junit-platform-console-standalone.jar`, then run

    java tools/RunTests.java

It compiles everything under `src/` into `build/` and runs every test.
