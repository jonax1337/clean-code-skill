The nightly run now moves reports older than 90 days into the monthly zips, compressed, and deletes the originals. All 31 tests pass with `python -m pytest`, including the new ones. I haven't run it against your real data, and nothing is committed.

**How it behaves**
- **Age:** it comes from the date in the file name, since your modification times aren't reliable. A report is archived from day 91.
- **Existing archives:** notes and other files in them are kept. A corrected report replaces the archived copy of the same name.
- **Safety:** originals are deleted only after the new zip has been written and read back. If an archive is damaged or a write fails, the originals stay, you get the problem in the cron mail, and the other months still get done.
- **Late corrections:** if a report changes while it's being archived, it's left for the next night.
- **Setting:** the 90 days is `archive_after_days` in `kilnlog.toml`.

**Also changed:** the helper that rewrites files (`kilnlog/files.py`) would have left each rewritten zip readable only by the account cron runs as, on Linux or similar. It now keeps the existing permissions, which also applies to `controller.log`. If an earlier log trim already restricted that file, fix its permissions once by hand.

**Before the first night**
- Run `python -m kilnlog.cli nightly --dry-run` on the studio machine to see how many reports would go into each zip. The first real run takes the whole backlog since your last manual round.
- Each zip is rebuilt next to the old one, so it needs a little free space. If the disk is completely full, free some first. Otherwise the run reports the failure and keeps the originals.