The nightly run now moves reports of firings more than 90 days old into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. The full test suite passes on this Windows machine, except for one skipped test: it checks file permissions, which Windows can't do. I haven't run this on your real data.

**How it works**
- **Age:** it goes by the date in the file name, not the modification time. The limit is a new setting, `archive_after_days = 90`, in `kilnlog.toml`.
- **Deleting originals:** each zip is written to a temporary file, read back and compared, then swapped into place. Only then are the originals deleted. If a correction arrives while this is running, it stays in `reports/` and is archived the next night.
- **Existing archives:** notes and other files in a zip are kept. A corrected report replaces the archived version.
- **Problems:** if a zip is damaged or a report can't be read, it is left alone and reported, and the rest still gets done. A damaged or password-protected zip keeps that month's reports in `reports/`, and you'll get mail every night until it's fixed.
- **Permissions:** a rewritten zip keeps the old zip's permissions, and a new one takes them from the reports. This is what the skipped test covers, so run `python -m pytest` on the studio machine if it's Linux or Mac.

**Before the first night**
- Run `python -m kilnlog.cli nightly --dry-run` to see which reports would move. It doesn't open the existing zips, so it won't warn you about damaged ones.
- The first run will probably clear a large backlog, and the mail will have one line per report.
- Each zip is rewritten next to the old one, so the disk needs enough free space for one extra monthly zip at a time.
- Once the originals are gone, the zip is the only copy on that machine. As you have to keep reports for ten years, make sure `archive/` is backed up.

I added tests for all of this except the password-protected case, and updated the README. Nothing is committed yet.