# greenhouse-control

Waters the beds of a greenhouse. It reads a plan, opens the valve of each bed when its time has come and closes it
again after the configured duration.

## Usage

```
npm start
```

This runs `node src/cli.js greenhouse.json` until it is interrupted. On Ctrl+C no new watering starts, the one in
progress is finished, and the process ends.

## The plan

| Field      | Meaning                                                                          |
| ---------- | -------------------------------------------------------------------------------- |
| `pumps`    | How many beds can be watered at the same time (default 1)                        |
| `name`     | Name of the bed, unique in the plan                                              |
| `valve`    | Number of the valve on the controller board                                      |
| `every`    | Water in this interval, such as `45m` or `6h`, at most `24h`                     |
| `daily`    | Water once a day at this local time, such as `06:30` (instead of `every`)        |
| `water`    | How long the valve stays open, such as `40s` or `12m`                            |
| `priority` | Beds with a higher priority go first when several wait for a pump (default 0)    |
| `retries`  | How often a failed watering is tried again (default 0)                           |

## Layout

- `src/config.js` reads and checks the plan, `src/time.js` parses durations and times of day.
- `src/scheduler.js` decides when each job runs. It knows nothing about water.
- `src/valves.js` opens and closes valves through the controller board (`src/board.js`).
- `src/controller.js` turns the plan into scheduler jobs.
- `src/journal.js` formats scheduler events as log lines.

## Tests

```
npm test
```

Plain `node --test`, no dependencies. Tests live in `tests/`, one file per module. Everything that waits takes a
`clock` (`src/clock.js`); tests pass the one from `tests/support/fake-clock.js`, so they never really wait.
