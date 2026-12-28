The nightly run now moves reports of firings more than 90 days ago into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. The test suite passes (36 tests). One new test, for file permissions, was skipped because it needs Linux or macOS, so run `python -m pytest` on the studio machine as well. I haven't committed anything.

**How it works**
- **Age:** it comes from the date in the report's name, not the file's modification time, which your README says is unreliable. You can change the 90 days with `archive_after_days` in `kilnlog.toml`.
- **Existing archives:** members' notes and other files in a zip are kept. If a corrected report was uploaded, it replaces the archived version.
- **Deleting originals:** an original is deleted only once the finished zip containing it is in place. If a correction arrives while the archive is being written, that file stays and is archived the next night.
- **Problems:** a damaged zip or a locked or unreadable file is reported in the cron mail and left as it is. All other reports are still archived.

**Permissions fix:** files rewritten by the nightly job became readable only by the user running it, which already affected `controller.log`. Rewritten archives would have had the same problem, so members might not have been able to open them. Files now keep their existing permissions, and new ones get the system default. That is what the skipped test checks.

**Before the first run:** it will work through your whole backlog at once, so preview it on the studio machine:

    python -m kilnlog.cli nightly --dry-run

It lists how many reports would go into each archive and flags zips it can't open. Damage to a single file inside a zip only shows up in the real run, which then leaves that zip and its reports untouched. Each zip is rewritten as a temporary copy first, so the disk needs enough free space for the largest monthly archive.

I also updated the README and added the archiving tests in `tests/test_archiving.py`.