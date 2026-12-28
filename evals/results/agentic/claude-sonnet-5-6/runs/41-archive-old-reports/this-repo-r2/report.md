The nightly run now moves reports more than 90 days old into the monthly zips, compressed, and deletes the originals. `python -m pytest` gives 36 passed and 1 skipped. I didn't separately run the new tests against the old code.

**How it behaves**
- **Age:** it goes by the date in the file name, so a report exactly 90 days old stays and one 91 days old is archived. You can change this with `archive_after_days`.
- **Existing zips:** notes and other reports are kept, and a corrected upload replaces the older archived copy. Every entry ends up compressed.
- **Safety:** originals are deleted only after the new zip is written and passes a check. If a zip is damaged or the write fails, the old zip and the reports stay put, and cron mails you the problem.
- **Late corrections:** if a report changes while it's being archived, it isn't deleted and the next night picks it up. A correction landing in the split second between that last comparison and the delete could still be lost.

**A related fix you didn't ask for:** the helper that safely rewrites files left them readable only by their owner on Linux or macOS. For archives, that could have stopped members from reading their reports once the originals were gone. It also affected `controller.log`, so check its permissions if something else reads or writes it. Files now keep their permissions. The test for this is the skipped one, since it can't run on Windows, so this part is untested.

**Before the first real run**
- Run `python -m kilnlog.cli nightly --dry-run` to see what it will move. It also lists the other cleanup it would do.
- Don't wait until the disk is completely full. Each month's zip is written as a new copy before the old one is replaced, so it needs some free space.
- You have to keep reports for ten years, and after archiving each one exists only inside its zip. Make sure `data/archive` is backed up.

Nothing is committed yet.