`nightly` now moves reports older than 90 days into the compressed archives (`archive/<kiln>/<YYYY-MM>.zip`) and deletes the originals. All tests pass except one skipped on Windows: it checks file permissions, which only works on Linux/macOS. Nothing is committed yet.

**How it works**
- **Age:** it goes by the date in the file name, because the README says modification times aren't reliable. The limit is `archive_after_days = 90` in `kilnlog.toml`.
- **Existing archives:** a corrected report replaces the archived version. Notes and everything else in the zip are kept.
- **Deleting originals:** this happens only after the new archive is completely written and in place. If a correction arrives while the job is running, the uploaded file stays and is archived the next night.
- **Problems:** if an archive is damaged or a report can't be read, it is reported and left untouched, and the rest still runs. If an original can't be deleted, the next night tries again.
- **Dry run:** `--dry-run` lists what would be archived and also flags damaged archives.

**Related change:** files that housekeeping rewrites used to end up readable only by the account running cron. That would have locked other members out of the archives, so rewritten files now keep their permissions and new ones get the normal defaults. This also applies to `controller.log`.

**Before the first night**
- Run `python -m kilnlog.cli nightly --dry-run` on the studio machine first. It also shows whether any of your hand-made archives are damaged.
- The first cron mail may be long, since it has one line for each report in the backlog.
- Each archive is rewritten as a temporary copy before it replaces the old one, so the disk needs room for one extra monthly zip. If it's completely full, those reports stay where they are and you'll see a problem in the mail.

I also updated the README.