The nightly housekeeping now moves firing reports older than 90 days into the monthly zips, compressed, and deletes the originals. All tests pass on this Windows machine except one that was skipped, because it checks file permissions that only exist on Linux/macOS. Nothing is committed yet, and I haven't run it on real studio data.

**How it works**
- **Age:** this comes from the date in the file name, since the README says modification times can't be trusted. The limit is a new setting, `archive_after_days = 90`, in `kilnlog.toml`.
- **Safe deletion:** each zip is rebuilt as a temporary file, checked, and only then swapped in. Originals are deleted after that, so an interrupted run or a full disk won't lose a report.
- **Existing zips:** members' notes and everything else already in a zip are kept.
- **Corrected reports:** a late correction replaces the archived version the next night. If one arrives while the archiving is running, it's left for the next run.
- **Problems:** a damaged zip or a locked file is reported and left alone, and the rest still gets done. `--dry-run` also lists what would be archived and flags zips it can't open.

**Two related fixes**
- **Permissions:** rewritten files, including `controller.log`, used to become readable only by the account running the cron job. Members could then have been locked out of the archives, so files now keep their permissions.
- **Lookups during a run:** `show` and `energy` no longer fail if a report is archived just as they read it.

**Before the first run**
- Try `python -m kilnlog.cli nightly --dry-run` on the studio machine. The first real run handles the whole backlog and prints a line per report, so expect one long cron mail.
- Each zip is rebuilt next to the old one, so the disk needs a little free space for that.
- After archiving, the zip is the only copy in the data directory. As you have to keep reports for ten years, make sure `data/archive` is backed up.