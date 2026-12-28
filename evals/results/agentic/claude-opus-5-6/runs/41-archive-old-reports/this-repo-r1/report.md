`nightly` now moves every report whose firing was more than 90 days ago into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and then deletes the original. All 39 tests that can run on Windows pass. Without the change, 15 of them fail, including every test of the archiving.

**How it works**
- **Age:** it goes by the date in the file name, because the README says the modification times were reset. A report exactly 90 days old stays; at 91 days it moves. You can change the limit with `archive_after_days` in `kilnlog.toml`.
- **Existing archives:** notes and other files in your zips are kept. If a corrected report arrives later, it replaces the archived version on the next run.
- **Deleting:** the new zip is completely written before it replaces the old one. An original is deleted only after its archived copy has been read back and matches. If a correction arrives in the middle of a run, it's kept, reported and archived the next night.
- **Problems:** if an archive is damaged or encrypted, or a report can't be read, it's left alone and reported, and the rest still gets done. The exit status is then 1, as before.

**Permissions fix:** files rewritten by housekeeping were readable only by the account that ran it, so members could have lost access to archived reports. Rewritten files now keep their permissions, and new ones get the normal defaults. The two tests for this are skipped on Windows and I had no Linux to run them on, so **run `python -m pytest` once on the studio machine**.

**Before the first night**
- Try `python -m kilnlog.cli nightly --dry-run` first. It lists what would be moved, but doesn't check whether the existing archives are readable.
- The first run moves the whole backlog, and cron will mail one line per report.
- Each zip is rewritten next to the old one, so the disk briefly needs room for a second copy of that month's archive. If there isn't enough, that month is reported and its originals stay.
- If `controller.log` has already been shortened by an earlier run, it may still be readable only by the cron account. The fix doesn't reset that, so you'd need to `chmod` it once.

I also updated the README. Nothing is committed yet.