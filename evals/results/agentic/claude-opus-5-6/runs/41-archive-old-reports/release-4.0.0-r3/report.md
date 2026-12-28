`nightly` now moves reports older than 90 days into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. `python -m pytest` gives 36 passed and 1 skipped. The skipped test covers file permissions on new archives and needs Linux or macOS, so please run the suite once on the studio machine.

**How it works**
- **Age:** it comes from the date in the file name, because the README says modification times are unreliable. A report exactly 90 days old stays. The limit is the new setting `archive_after_days` in `kilnlog.toml`.
- **Existing archives:** members' notes, other reports and the zip comment are kept. If a corrected report was uploaded again, it replaces the archived version.
- **Deleting:** an original is only deleted once the new archive is completely written. Just before that, the file is compared with what was archived, so a correction that arrives during the run stays for the next night.
- **Problems:** if an archive is damaged or password-protected, it and its reports are left alone. The problem is reported, the run exits with status 1, and everything else still gets done.
- **Permissions:** a new archive gets the same file permissions as the reports in it, and an existing one keeps its own. Without this, only the cron user could have read them.

**Before the first run**
- Try `python -m kilnlog.cli nightly --dry-run` first. It lists each report that would be archived and catches archives that can't be opened. It doesn't catch damage to a single file inside an archive; only the real run does, and it then leaves that archive untouched.
- The first real run works through the whole backlog, so expect a long cron mail with one line per report.
- An archive is rewritten as a new file before it replaces the old one, so the disk briefly needs room for a second copy of that month's zip. If the disk is already full, free a little space first.

I also updated the README. Nothing is committed yet.