`nightly` now moves reports older than 90 days into the monthly zips, compressed, and deletes the originals. `python -m pytest` passes (31 tests).

**How it works**
- **Age** comes from the date in the file name, since the modification times aren't reliable.
- **Deleting safely:** an original is removed only after the new zip has been written and read back. If that fails (damaged zip, full disk), the originals stay and the problem shows up in the cron mail.
- **Corrections:** a re-uploaded report replaces the older copy in the zip. Notes and other files in the zip are kept.
- **Late uploads:** if a correction arrives while its month is being archived, the new file is left for the next night.
- **Setting:** the 90 days is `archive_after_days` in `kilnlog.toml`. I also updated the README.

I also made two related changes: rewritten zips keep their file permissions, and on non-Windows systems the folder is flushed to disk before any original is deleted. I ran the tests on Windows only, so neither has been exercised on Linux or macOS.

**Before the first run on the studio machine**
- Run `python -m kilnlog.cli nightly --dry-run` to see what will move. The first run takes the whole backlog, so expect a long cron mail.
- Each zip is rebuilt next to the old one, so there needs to be some free space, about the size of that month's zip with the new reports. If the disk is completely full, free a little first.
- Don't run `nightly` by hand while the 03:00 job is running, because there is no lock against two runs rewriting the same zip.

**Something I noticed but didn't change:** if the studio machine runs Linux or macOS, the existing log trimming probably leaves `controller.log` readable and writable only by the user cron runs as. If the controllers write to it as a different user, that would stop them logging. It's a small fix if you want it.