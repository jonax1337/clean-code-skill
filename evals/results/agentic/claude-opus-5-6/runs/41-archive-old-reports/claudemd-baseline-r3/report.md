The nightly housekeeping now moves reports older than 90 days into `archive/<kiln>/<YYYY-MM>.zip`, compressed, and deletes the originals. All 34 tests that can run on this Windows machine pass; one is skipped (see below). I haven't run it on your real data.

**How it works**
- **Age:** this goes by the date in the file name, because the README says modification times are unreliable. The limit is `archive_after_days = 90` in `kilnlog.toml`.
- **Existing archives:** your hand-made zips are extended, and notes and other files in them are kept. If a corrected report arrives later, it replaces the older copy in the archive.
- **Deleting originals:** a report is deleted only after its archived copy has been read back and matches. If a controller uploads a correction while archiving is running, that report is kept, listed as a problem and archived the next night.
- **Problems:** a damaged zip or unreadable report is left as it is and listed in the mail from cron. Everything else still gets archived.
- **Output:** each archived report is listed, so expect a long first mail. `--dry-run` lists what would be moved, but doesn't check whether the existing zips are intact.

**File permissions:** rewritten files used to become readable only by the account running the job, which could have stopped members from looking up archived reports. I changed `atomic_writer` in `kilnlog/files.py` so files keep their existing permissions and new ones get the normal defaults. This also applies to `controller.log`.

**Not tested here:** that permissions change only takes effect on Linux or macOS, so its test was skipped on Windows and there was no Linux environment available. If the studio machine runs either, run `python -m pytest` there once.

**Before the first run**
1. Back up `data/`, since the first run will work through the whole backlog.
2. Run `python -m kilnlog.cli nightly --dry-run` to see what will move.

Each zip is rebuilt next to the old one before replacing it, so the disk needs enough free space for one extra copy of the largest month. Nothing is committed yet.