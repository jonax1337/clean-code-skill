The nightly run now moves reports more than 90 days old into their kiln's monthly zip, compressed, and deletes the originals. All 34 tests pass on this Windows machine, including the new ones in `tests/test_archiving.py`. I haven't run it on your real data, and I haven't committed anything.

**How it behaves**
- Age is taken from the date in the file name, since your README says modification times can't be trusted.
- An original is deleted only after the new zip has been written and read back successfully.
- Notes and other files already in a zip are kept. A corrected report replaces the older version in the archive.
- If a zip is damaged, the disk is full or a file can't be read, the originals involved stay and the problem appears in the cron mail. Other months are still processed.
- The 90 days is `archive_after_days` in `kilnlog.toml`.

**Before the first real run**
- Run `python -m kilnlog.cli nightly --dry-run` to see what would move. It checks that existing zips can be opened, but doesn't test writing.
- Each zip is rebuilt next to the old one, so the disk needs some free space, roughly the size of that month's new zip. If it's completely full, free a little first.

**Limits**
- If a controller uploads a correction in the split second between the last check and the delete, that correction would be lost. This is very unlikely, but closing the gap fully would need a more involved handover.
- New zips get the same file permissions as the reports, and rebuilt ones keep their own, so members who could read them still can. The tests only check that the permissions are requested, not their effect on Linux. The extra step that protects against power cuts is skipped on Windows, so it hasn't run here either.