The nightly run now moves reports of firings more than 90 days old into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and then deletes the originals. The test suite gives 34 passed and 1 skipped. The skipped test covers file permissions, which only apply on Linux/Mac, so that part hasn't been run on this Windows machine.

**How it behaves**
- **Age:** this goes by the date in the file name, not the modification time. A report exactly 90 days old stays. You can change the limit with `archive_after_days` in `kilnlog.toml`.
- **Existing archives:** each zip is rebuilt with everything already in it, including members' notes. If a report was corrected later, the copy from `reports/` replaces the archived one.
- **Deleting originals:** an original is deleted only once the new zip is safely in place. If a controller uploads a correction during the run, that file is kept and archived the next night. A tiny gap remains between that last check and the delete.
- **Problems:** a damaged archive or unreadable report is reported and left untouched, and the rest still gets done. The run then exits with status 1, as it does for other problems.
- **Dry run:** `--dry-run` lists what would be archived and also flags archives it can't open. Damage inside a single zip entry only shows up in the real run.

**Permissions change:** rewritten files used to end up readable only by the account running cron, which could have stopped members from opening archived reports. I fixed this in the shared `atomic_writer`, so `controller.log` now keeps its permissions too.

**Before the first night**
- Run `python -m kilnlog.cli nightly --dry-run` on the studio machine, and `python -m pytest` too if it runs Linux, to cover the skipped test.
- The first run handles the whole backlog and prints one line per report, so expect a long email from cron.
- Rebuilding a zip briefly needs free space for a second copy of it. If the disk is already full, that month is reported as a problem and its reports stay where they are.

I also updated the README. Nothing is committed yet.