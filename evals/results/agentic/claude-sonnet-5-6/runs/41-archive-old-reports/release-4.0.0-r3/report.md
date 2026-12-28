The nightly run now moves reports more than 90 days old into the monthly zips, compressed, and deletes the originals. `python -m pytest` gave 35 passed, 1 skipped. The skipped test checks Linux file permissions and can't run on Windows, so run the tests once on the studio machine if it uses Linux, as the cron setup suggests.

**How it works**
- Age comes from the date in the file name, not the file's modification time, because those were reset in the move.
- Files already in an archive, such as members' notes, are kept. A corrected report replaces the older copy.
- An original is deleted only after the new zip has been written, checked and put in place.
- If an archive is damaged or a file can't be processed, the originals stay, the problem goes into the cron mail and the other months are still processed.
- `--dry-run` lists what would be archived, and the age limit is `archive_after_days` in `kilnlog.toml`.
- Rewritten archives keep their old permissions, so they don't end up readable only by the cron user.

**Before the first run**
- **Preview it:** run `python -m kilnlog.cli nightly --dry-run`. The first real run takes the whole backlog since your last manual cleanup, and the cron mail will have one line per report.
- **Free space:** each month's zip is written alongside the old one before replacing it, so the disk needs that much room. If it's completely full, the run reports the problem and keeps the originals.
- **Backups:** once the originals are gone, the zips are the only copy on this machine of records you have to keep for ten years. Make sure they're backed up somewhere else.

A correction that arrives while its month is being archived is kept for the next night. There is still a split-second gap between that last check and the deletion, which I don't expect to matter for a 3 a.m. job.

I also updated the README. Nothing is committed yet.