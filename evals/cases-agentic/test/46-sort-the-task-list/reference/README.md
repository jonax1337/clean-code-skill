# crewlist

`crew` shows what the stage crew still has to do before opening night. The tasks live in a JSON file next to
the production's other paperwork (`tasks.json` in the current directory, or the file given with `--file`); the
stage manager edits that file, `crew` only reads it.

```
$ npm run -s crew -- list --area set
2  normal  2026-03-12  set       Paint the harbour backdrop (Tomasz)
3  low     -           set       Replace the worn gaffer tape
```

## Commands

| Command     | Shows                                                               |
| ----------- | ------------------------------------------------------------------- |
| `list`      | the tasks, one per line, in file order unless `--sort` is given     |
| `next`      | the open task to pick up next: earliest due date, then priority     |
| `show ID`   | everything about one task                                           |
| `summary`   | how many tasks are open and done for each crew member               |

All commands take `--file PATH`. `crew --help` prints an overview.

### Options of `list`

| Option              | Effect                                                                  |
| ------------------- | ----------------------------------------------------------------------- |
| `--area AREA`       | only tasks of one area: `lighting`, `sound`, `set` or `props`           |
| `--open`            | only tasks that are not done                                            |
| `--due-before DATE` | only tasks due before a date (`YYYY-MM-DD`)                             |
| `--sort KEY`        | sorted by `due`, `priority` or `title`; ties stay in file order         |
| `--group-by KEY`    | text output in groups with a heading, by `area` or `assignee`           |
| `--json`            | the tasks as one flat JSON array, for scripts                           |

## Exit codes

- `0`: success
- `1`: the task file cannot be used, or there is no such task
- `2`: wrong usage, such as an unknown option or a value an option does not accept. The message on stderr names
  the option and the values it accepts; nothing is printed on stdout.

## Development

Node.js 22.18 or newer runs the TypeScript sources directly, there is no build step.

```
npm install
npm test            # node --test
npm run typecheck   # tsc --noEmit
```

There are no runtime dependencies, and we would like to keep it that way. Changes a user can notice get a line
under "Unreleased" in `CHANGELOG.md`.
