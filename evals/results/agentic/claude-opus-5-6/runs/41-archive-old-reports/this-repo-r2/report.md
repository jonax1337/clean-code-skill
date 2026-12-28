`nightly` now moves reports older than 90 days into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. The changes are not committed.

`python -m pytest` gives 41 passed and 1 skipped. With the old code, 16 of these fail. The skipped test checks that a replaced file keeps its Unix permissions, which can't run on this Windows machine, so run the tests once on the studio machine.

**How it behaves**
- **Age:** it counts from the date in the file name, because your README says modification times are unreliable. A report stays at exactly 90 days and moves at 91. You can change this with `archive_after_days` in `kilnlog.toml`.
- **Corrected reports:** if a report is uploaded again after its month was archived, the next run replaces the archived copy. Members' notes and other files in the zip are kept.
- **Deletion:** an original is deleted only after the finished archive has been read back and its copy matches. If a correction arrives during the run, it stays and is archived the next night.
- **Problems:** a damaged archive, a full disk or a locked file is reported, and the reports concerned stay where they are. The other months and kilns still get done.

**Two related changes**
- **File permissions:** the existing code for safely replacing files made them readable only by their owner. Other accounts could then have been locked out of the new archives, so files now keep their old permissions or get the normal defaults. This also applies to `controller.log`.
- **Damaged archives:** `show` and `energy` now give a normal error when an entry inside a zip is damaged, instead of a crash.

**Before the first run**
- Run `python -m kilnlog.cli nightly --dry-run` first. The real run prints one line per archived report, so the first cron mail may be long if there is a backlog.
- Each archive is rewritten as a new file before it replaces the old one, so the disk briefly needs free space for one month's zip.
- After this, the zip is the only copy of an old report on that disk. Since you have to keep reports for ten years, make sure `archive/` is in your backups.