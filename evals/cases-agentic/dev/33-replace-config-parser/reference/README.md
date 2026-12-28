# waterline

Works out the daily watering plan for a greenhouse site from its site file. The controller on each site runs `plan`
in the early morning and feeds the output to the valve gateway.

    python -m waterline.cli plan sites/glasshouse.ini --date 2026-07-01
    python -m waterline.cli show sites/glasshouse.ini

`plan` prints the valve runs of one day (today without `--date`). `show` prints the site file as waterline sees it:
`extends` and variables are resolved, so the output is a complete site file of its own. The gateway token is masked.

## Layout

- `waterline/config.py`: reads site files with `configparser` and gives typed access to their values (`Config`).
- `waterline/settings.py`: turns a site file into `Settings`.
- `waterline/plan.py`: the watering plan for one day.
- `waterline/cli.py`: command line entry point.
- `sites/`: the site files. `sites/common.ini` holds what the sites share.
- `scripts/check_sites.py`: reads every site file, for use before a rollout. It needs no tokens.

## Site files

Site files are INI files in UTF-8, edited by hand by the growers.

| Section | Keys |
| --- | --- |
| `[site]` | `name`, `extends`, `skip_dates` (days without watering, separated by commas) |
| `[gateway]` | `url`, `token`, `log_file` (a `strftime` pattern) |
| `[limits]` | `max_run`, the longest a valve may stay open |
| `[zone NAME]` | `valve`, `run_time`, `moisture_below` (percent, optional), `enabled` (`yes` or `no`, default `yes`) |
| `[schedule]` | one line per start time: `06:30 = North Bed, Herbs` |
| `[contacts]` | one line per person: `Mia = mia@glasshouse.example`. The name is printed as written. |

- `extends = common.ini` takes everything from another file, relative to the one that names it, and the file's own
  keys win over it. The other file may extend a third one.
- `${NAME}` in a value is replaced by that environment variable, character for character. Only the values that are
  in effect count: a site with its own token does not need the shared one to be set. A missing variable is an error.
- When a key appears twice, the last one wins, so a temporary override can go at the end of the file.
- `#` starts a comment, on its own line or after a value and a space. A line that starts with a space continues the
  value above it.
- Durations are written `45s`, `12m`, `2h` or `1h30m`.

A site file with a mistake stops the command with exit status 2 and one line on stderr. For a line that cannot be
read this is `error: FILE:LINE: ...`, with the file that contains the line; for a bad or missing value it names the
section and the key.

## Tests

    python -m pytest
