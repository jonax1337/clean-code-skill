import os
from datetime import date, datetime
from pathlib import Path

import pytest

from kilnlog.housekeeping import run_housekeeping
from kilnlog.settings import Settings

TODAY = date(2026, 1, 20)


def written_on(path: Path, year: int, month: int, day: int) -> Path:
    timestamp = datetime(year, month, day, 12).timestamp()
    os.utime(path, (timestamp, timestamp))
    return path


def test_unfinished_uploads_are_removed_after_two_days(studio):
    stale = written_on(studio.upload("east", "2026-01-17-0233.csv.part"), 2026, 1, 17)
    recent = written_on(studio.upload("east", "2026-01-18-0234.csv.part"), 2026, 1, 18)

    result = run_housekeeping(studio.settings, TODAY)

    assert result.removed_uploads == ["east/2026-01-17-0233.csv.part"]
    assert not stale.exists()
    assert recent.exists()


def test_a_long_log_keeps_its_last_lines(studio):
    log = studio.data_dir / "controller.log"
    log.parent.mkdir()
    log.write_bytes(b"one\ntwo\nthree\n")

    result = run_housekeeping(Settings(studio.data_dir, log_lines_kept=2), TODAY)

    assert log.read_bytes() == b"two\nthree\n"
    assert result.removed_log_lines == 1


def test_an_upload_that_cannot_be_removed_does_not_stop_the_rest(studio, monkeypatch):
    locked = written_on(studio.upload("east", "2026-01-10-0220.csv.part"), 2026, 1, 10)
    other = written_on(studio.upload("west", "2026-01-10-0087.csv.part"), 2026, 1, 10)
    unlink = Path.unlink

    def refuse_locked(path: Path, missing_ok: bool = False) -> None:
        if path == locked:
            raise PermissionError("in use")
        unlink(path, missing_ok)

    monkeypatch.setattr(Path, "unlink", refuse_locked)

    result = run_housekeeping(studio.settings, TODAY)

    assert not other.exists()
    assert len(result.problems) == 1
    assert "east/2026-01-10-0220.csv.part" in result.problems[0]


def test_a_dry_run_reports_but_changes_nothing(studio):
    stale = written_on(studio.upload("east", "2026-01-10-0220.csv.part"), 2026, 1, 10)

    result = run_housekeeping(studio.settings, TODAY, dry_run=True)

    assert result.removed_uploads == ["east/2026-01-10-0220.csv.part"]
    assert stale.exists()


def test_an_empty_data_directory_is_fine(tmp_path):
    result = run_housekeeping(Settings(tmp_path / "missing"), TODAY)

    assert result.problems == []


@pytest.mark.parametrize("name", ["calibration.json", "2026-01-19-0236.csv"])
def test_other_files_are_left_alone(studio, name):
    path = written_on(studio.upload("east", name), 2025, 6, 1)

    run_housekeeping(studio.settings, TODAY)

    assert path.exists()
