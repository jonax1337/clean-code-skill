# sparebox

Keeps track of the spare parts of a bicycle repair co-op, from the command line of the workshop computer.

```console
$ sparebox add brake-pad 12
added 12 pcs of brake-pad
$ sparebox hold brake-pad 4 job-17
held 4 pcs of brake-pad for job-17
$ sparebox list
brake-pad               12 pcs  (4 held)
```

## Commands

| Command | Description |
| --- | --- |
| `add <part> <quantity> [unit]` | Put stock in; a new part is created (default unit `pcs`) |
| `take <part> <quantity>` | Take stock out, as far as it is not on hold |
| `hold <part> <quantity> <job>` | Reserve stock for a job; holding more for the same job adds up |
| `release <part> <job>` | Give up what a job has on hold |
| `merge <from> <into>` | Fold one part into another, with its stock and its holds; `<from>` is gone afterwards |
| `list` | Show all parts |
| `holds` | Show what is on hold for which job |
| `history` | Show all changes, oldest first |
| `undo` | Take back the latest change; repeat it to go back further |
| `help` | Show the usage text |

Parts and jobs can be typed in any case, with spaces or underscores for dashes: `Brake_Pad` is `brake-pad`.

A part has one unit for good. Stock in another unit is refused, because there is no way to add metres to pieces.

Stock on hold is promised to its job until the job gives it up.

Every command that changes the stock ends up in the history and can be undone. With `--dry-run` such a command
only prints what it would do.

## Data

Everything is stored in one text file, `sparebox.txt` in the current directory or the file named by
`SPAREBOX_FILE`. Its lines are tab-separated: `part` and `hold` lines are the current stock, `done` lines the
history.

Exit codes: 1 when a command cannot be carried out, 2 when it was typed wrong.

## Development

```console
cargo test
```

`tests/` runs whole commands against a data file; the modules in `src/` have their own unit tests where that is
not enough.
