The nightly run now moves reports more than 90 days old into their monthly zip, compressed, and deletes the originals. All 33 tests pass with `python -m pytest`, including the new ones. I haven't run it on your real data, and I haven't committed anything.

**How it behaves**
- **Age:** it goes by the date in the file name, not the file's modification time. You can change the 90 days with `archive_after_days` in `kilnlog.toml`.
- **Deleting:** an original is deleted only after the new zip has been written and read back successfully. If the zip is damaged or can't be written, the originals stay and you get the usual cron mail. Other kilns and months are still processed.
- **Corrections:** a re-uploaded report replaces the archived version, so the old version is gone. One uploaded while its month is being archived is left for the next night.
- **Your notes:** other files already in the zips are kept.
- **Permissions:** an existing zip keeps its permissions, and a new one takes them from one of its reports, so other users can still read them.

**Before the first real run**
- **Preview it:** run `python -m kilnlog.cli nightly --dry-run`. The first run will take the whole backlog since you last archived by hand. The preview lists the files but doesn't check whether the existing zips are readable.
- **Free some space if the disk is nearly full:** each month's new zip is written next to the old one before replacing it. If there isn't room, that month is reported and left as it is.

**One thing I noticed but didn't change:** on Linux or macOS, the existing log shortening probably leaves `controller.log` readable and writable only by the user who runs cron. That could matter if the controllers or anyone else write to or read that log as a different user. I can fix it if so.