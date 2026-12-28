The nightly housekeeping now moves reports older than 90 days into the monthly zips, compressed, and deletes the originals. After my last change, `python -m pytest` gave 36 passed and 1 skipped. The skipped test checks file permissions and only runs on Linux or macOS, so that part is untested. I haven't run it against your real data, and nothing is committed.

**How it behaves**
- **Age:** it's counted from the date in the file name, so a report from exactly 90 days ago stays. You can change the limit with `archive_after_days` in `kilnlog.toml`.
- **Existing archives:** notes and other reports already in a zip are kept. A corrected report **replaces the older copy** in the zip.
- **Deleting:** an original is removed only after its archive has been written and read back. If a zip is damaged or a write fails, the originals stay and cron mails you the problem.

**Before the first real run**
- Run `python -m kilnlog.cli nightly --dry-run` on the studio machine. It lists what would be archived, and the first list may be long if there's a backlog.
- Each zip is rewritten as a new copy before it replaces the old one, so it needs a little free space. If the disk is completely full, free some first.

**Limits**
- If a controller uploads a correction in the split second between the final check and the delete, that correction would be lost. This is very unlikely at 03:00.
- Separately from this change: if the studio machine runs Linux, shortening `controller.log` probably leaves it readable and writable only by the cron user. Check that the controllers can still write to it; I can fix that if needed.