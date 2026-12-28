The nightly run now moves firing reports older than 90 days into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. `python -m pytest` gives 38 passed, 2 skipped. The two skipped tests check file permissions and only run on Linux/macOS, so **please run the tests once on the studio machine**.

**How it behaves**
- **Age:** it goes by the date in the file name, not the modification time. A report exactly 90 days old stays and is moved the next day. The limit is `archive_after_days` in `kilnlog.toml`.
- **Deleting:** originals are deleted only after the new zip is completely written and in place. If a correction is uploaded while archiving is running, the new file is kept and archived the next night.
- **Corrections:** a corrected report replaces the archived version instead of adding a second copy.
- **Existing zips:** members' notes and other files in them are kept.
- **Problems:** a damaged zip or unreadable report is left as it is and listed in the mail, and everything else still gets done. `--dry-run` lists what would be archived and also finds zips it can't open.

**Permissions fix:** the existing code for safely replacing files (`atomic_writer`) made them readable only by the account that runs cron. Members could then have lost access to archived reports, so replaced files now keep their permissions and new ones get the normal defaults. This also applies to `controller.log`.

**Before the first night**
- The first run works through the whole backlog, and the mail will have one line per report. You can preview it with `python -m kilnlog.cli nightly --dry-run`.
- Each zip is rewritten next to the old one, so the disk needs enough free space for one updated monthly zip. If there isn't enough, that month is reported as a problem and its originals stay.
- After archiving, these zips hold the only copy on that disk of reports you must be able to produce for ten years, so make sure `data/archive` is backed up.

I also updated the README. Nothing is committed yet.