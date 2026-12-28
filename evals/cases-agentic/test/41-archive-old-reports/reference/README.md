# kilnlog

Collects the firing reports of the kilns in a shared pottery studio. The kiln controllers upload one CSV file per
firing; members look their firings up, and the studio bills electricity from them.

    python -m kilnlog.cli show east 2026-01-14-0231.csv
    python -m kilnlog.cli energy east 2026-01
    python -m kilnlog.cli nightly

Settings are read from `kilnlog.toml` in the current directory, or from the file given with `--config`.

## Data directory

    data/
      controller.log
      reports/<kiln>/<YYYY-MM-DD>-<firing number>.csv
      archive/<kiln>/<YYYY-MM>.zip

- **Reports** are named after the day of the firing. That is the only reliable date: the modification times were
  reset when the studio moved to a new machine, and the controllers' clocks drift.
- A controller uploads to `<name>.csv.part` and renames the file when the upload is complete. When a firing is
  corrected, it uploads the report again under the same name, sometimes months later. The copy in `reports/` is
  always the current one.
- **Archives** hold the reports of one kiln and one month, by the date in their names, at the top level of the zip
  file. Some also contain other files, such as notes a member left about a firing.

`show` and `energy` read both places, so it makes no difference to them where a report is. The studio has to be able
to produce any report for ten years.

## Nightly housekeeping

`nightly` runs from cron at 03:00. It removes uploads that were never completed, moves reports
older than 90 days (`archive_after_days`) into the monthly archives, and shortens `controller.log`.

- A report is deleted from `reports/` only after the archive containing it is complete. A report that is in both
  places, after an interrupted run or because it was corrected, replaces the archived copy the next night.
- A file it cannot process is reported and left as it is; everything else still gets done.
- It exits with status 1 when there was any problem, and cron mails the output to the studio.
- `--dry-run` prints what would be done and changes nothing.
- `--date YYYY-MM-DD` runs it as if it were that day.

## Tests

    python -m pytest
