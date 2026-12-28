The nightly run now moves reports more than 90 days old into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. Tests: 32 passed, 1 skipped. The skipped one checks file permissions and needs Linux or macOS, so that part is untested here. I haven't run it against your real data.

**How it behaves**
- **Age** is taken from the date in the file name, since the modification times aren't reliable. A report exactly 90 days old stays.
- **Deleting:** the new zip is written separately and read back before it replaces the old one, and only then are the originals removed. If the disk is full or an archive is damaged, those originals stay and you get the problem in the cron mail.
- **Existing archives:** notes and other files in them are kept.
- **Corrections:** a re-uploaded report replaces the archived version, so the old version is gone. If one arrives while its month is being archived, it is normally left for the next night. There is still a split-second window between the final check and the delete.
- **Setting:** you can change the 90 days with `archive_after_days` in `kilnlog.toml`.

**Before the first run**
- Run `python -m kilnlog.cli nightly --dry-run` to see what would move. If it has been a while since you archived by hand, the list and the first cron mail could be long.
- After archiving, the zip is the only copy on that machine. With a ten-year requirement, make sure `archive/` is backed up.

**Something else I noticed:** on Linux or macOS, the existing log shortening leaves `controller.log` readable and writable only by the user cron runs as. If the controllers or anyone else write to it under a different account, that will break. I didn't change it, but it's a small fix if you want it.

The changes are not committed.