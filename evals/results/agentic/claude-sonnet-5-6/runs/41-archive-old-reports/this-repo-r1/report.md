The nightly run now moves reports older than 90 days into the monthly zips, compressed, and deletes the originals. `python -m pytest` gives 35 passed and 1 skipped. I haven't run it on your real data, and nothing is committed.

**How it behaves**
- Age comes from the date in the file name, since your modification times aren't reliable. A report exactly 90 days old stays, and one 91 days old is archived. You can change the number with `archive_after_days` in `kilnlog.toml`.
- Existing archives keep their other files, such as members' notes. A corrected report replaces the archived copy.
- Originals are deleted only after the new zip has been written. If writing fails (disk full, damaged archive), the old zip and the reports stay, and cron mails you the problem.
- If a controller uploads a correction while its month is being archived, the file isn't deleted and gets picked up the next night. There is still a split-second gap between that check and the deletion.

**Before the first run**
- Try `python -m kilnlog.cli nightly --dry-run`. It lists every report it would move, which could be a long list the first time. It doesn't open the zips, so it won't warn you about damaged ones.
- Each zip is rebuilt next to the old one before replacing it, so it needs some free space. If the disk is completely full, free a little first.

**One other change:** the helper that safely replaces files would have left rewritten zips readable only by the account cron runs as. It now keeps a file's existing permissions, and a new zip gets the report's permissions. This also applies to `controller.log` when it's shortened. The test for this is the skipped one, because it can't run on Windows, so run the tests once on the studio machine if it isn't a Windows one.