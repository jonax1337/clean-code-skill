The nightly housekeeping now moves reports older than 90 days into the monthly zip archives, compressed, and then deletes the originals. `python -m pytest` gives 37 passed and 2 skipped. The skipped tests check file permissions and only run on Linux or macOS, so **run the tests once on the studio machine** if it runs either. Nothing is committed yet.

**How it works**
- **Age:** it goes by the date in the file name, because the README says modification times are unreliable. A report from exactly 90 days ago stays; at 91 days it moves. You can change this with `archive_after_days` in `kilnlog.toml`.
- **Existing archives:** members' notes and other files in them are kept. If a corrected report arrives later, it replaces the archived version the next night.
- **Deleting:** an original is deleted only once the new archive is completely written. If a correction arrives while archiving is running, that file stays for the next night.
- **Problems:** if an archive is damaged or the disk is full, the archive and the reports stay as they are. The problem goes into the cron mail, and everything else still gets done.

`show` and `energy` find archived reports as before. I also updated the README.

**One related fix:** files rewritten by the housekeeping became readable only by the account that runs it. That would have stopped other users from reading the archives, so existing files now keep their permissions and new ones get the normal defaults. This also applies to `controller.log`.

**Before the first night**
- Run `python -m kilnlog.cli nightly --dry-run` first. It lists every report that would move and checks that the existing archives for those months are readable. The first real run works through the whole backlog, so expect a long mail.
- Each archive is rewritten as a new copy before the old one is replaced. The disk therefore briefly needs room for a second copy of one month's archive, so free up a little space first if it's completely full.
- After this, an archived report exists only in its zip file. As you have to keep reports for ten years, make sure `data/archive` is backed up.