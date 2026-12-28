The nightly housekeeping now moves reports older than 90 days into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. All 36 tests pass with `python -m pytest`. I haven't run it against real studio data, and nothing is committed.

**How it behaves**
- **Age:** it goes by the date in the file name, not the modification time. A report exactly 90 days old stays.
- **Existing archives:** notes and other files in them are kept. A corrected report replaces the archived copy.
- **Deleting:** an original is removed only after the new zip has been written and read back successfully. If an archive is damaged or the write fails, the originals stay and the problem shows up in the cron mail.
- **Corrections during the run:** if a report changes while it's being archived, it stays for the next night. A very small gap remains between that last check and the deletion.
- **Permissions:** new and rewritten archives get normal file permissions, not the owner-only ones the existing file-writing helper would give them. On this Windows machine the test only checks that the permissions are set, not their effect on the studio machine.

The age limit is `archive_after_days` in `kilnlog.toml`. The new code is mainly in `kilnlog/archiving.py` and `kilnlog/housekeeping.py`, and I updated the README.

**Before the first real run**
- Run `python -m kilnlog.cli nightly --dry-run` on the studio machine. The first run takes everything that has built up since your last manual pass, so the list may be long.
- Updating a zip means writing a new copy before the old one is replaced, so it needs a little free space. If the disk is completely full, free some first.