import errno
import os
import zipfile
from datetime import date, datetime
from pathlib import Path

import pytest

from kilnlog.housekeeping import run_housekeeping
from kilnlog.reports import ReportId
from kilnlog.settings import Settings
from kilnlog.store import ReportStore
from tests.conftest import REPORT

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


def archived(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        assert len(set(archive.namelist())) == len(archive.namelist())
        return {name: archive.read(name) for name in archive.namelist()}


def test_reports_older_than_ninety_days_move_to_the_archive_of_their_month(studio):
    september = studio.upload("east", "2025-09-30-0150.csv", b"september")
    october = studio.upload("east", "2025-10-21-0161.csv", b"october")
    ninety_days_old = studio.upload("east", "2025-10-22-0162.csv")

    result = run_housekeeping(studio.settings, TODAY)

    archives = studio.data_dir / "archive" / "east"
    assert archived(archives / "2025-09.zip") == {september.name: b"september"}
    assert archived(archives / "2025-10.zip") == {october.name: b"october"}
    assert not september.exists() and not october.exists()
    assert ninety_days_old.exists()
    assert result.archived_reports == [f"east/{september.name}", f"east/{october.name}"]


def test_archived_reports_are_compressed(studio):
    studio.upload("east", "2025-09-30-0150.csv", REPORT * 100)

    run_housekeeping(studio.settings, TODAY)

    with zipfile.ZipFile(studio.data_dir / "archive" / "east" / "2025-09.zip") as archive:
        (entry,) = archive.infolist()
    assert entry.compress_size < entry.file_size / 10


def test_an_existing_archive_is_extended_and_corrected_reports_are_replaced(studio):
    path = studio.archive(
        "east", "2025-09", {"2025-09-01-0140.csv": b"1", "2025-09-02-0141.csv": b"wrong", "notes.txt": b"n"}
    )
    studio.upload("east", "2025-09-02-0141.csv", b"corrected")
    studio.upload("east", "2025-09-03-0142.csv", b"3")

    run_housekeeping(studio.settings, TODAY)

    assert archived(path) == {
        "2025-09-01-0140.csv": b"1",
        "2025-09-02-0141.csv": b"corrected",
        "2025-09-03-0142.csv": b"3",
        "notes.txt": b"n",
    }


def test_a_full_disk_leaves_reports_and_archive_as_they_were(studio, monkeypatch):
    path = studio.archive("east", "2025-09", {"2025-09-01-0140.csv": b"1"})
    before = path.read_bytes()
    report = studio.upload("east", "2025-09-03-0142.csv")

    def disk_full(descriptor: int) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr(os, "fsync", disk_full)

    result = run_housekeeping(studio.settings, TODAY)

    assert path.read_bytes() == before
    assert list(path.parent.iterdir()) == [path]
    assert report.exists()
    assert result.archived_reports == []
    assert len(result.problems) == 1


def test_an_unreadable_report_stays_and_the_others_are_archived(studio, monkeypatch):
    unreadable = studio.upload("east", "2025-09-02-0141.csv")
    readable = studio.upload("east", "2025-09-03-0142.csv")
    read_bytes = Path.read_bytes

    def refuse_unreadable(path: Path) -> bytes:
        if path == unreadable:
            raise PermissionError("access denied")
        return read_bytes(path)

    monkeypatch.setattr(Path, "read_bytes", refuse_unreadable)

    result = run_housekeeping(studio.settings, TODAY)

    assert unreadable.exists()
    assert not readable.exists()
    assert list(archived(studio.data_dir / "archive" / "east" / "2025-09.zip")) == [readable.name]
    assert len(result.problems) == 1
    assert "east/2025-09-02-0141.csv" in result.problems[0]


def test_a_report_that_could_not_be_deleted_is_finished_the_next_night(studio, monkeypatch):
    report = studio.upload("east", "2025-09-02-0141.csv")

    def refuse(path: Path, missing_ok: bool = False) -> None:
        raise PermissionError("in use")

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", refuse)
        first = run_housekeeping(studio.settings, TODAY)
    assert report.exists()
    assert first.archived_reports == []
    assert len(first.problems) == 1

    second = run_housekeeping(studio.settings, TODAY)

    assert not report.exists()
    assert second.problems == []
    assert archived(studio.data_dir / "archive" / "east" / "2025-09.zip") == {report.name: REPORT}


def test_a_damaged_archive_is_reported_and_other_months_are_archived(studio):
    damaged = studio.archive("east", "2025-09", {})
    damaged.write_bytes(b"not a zip file")
    stuck = studio.upload("east", "2025-09-02-0141.csv")
    other = studio.upload("east", "2025-10-02-0155.csv")

    result = run_housekeeping(studio.settings, TODAY)

    assert damaged.read_bytes() == b"not a zip file"
    assert stuck.exists()
    assert not other.exists()
    assert ReportStore(studio.data_dir).read("east", ReportId.from_name(other.name)) == REPORT
    assert len(result.problems) == 1


def test_a_dry_run_archives_nothing(studio):
    report = studio.upload("east", "2025-09-02-0141.csv")

    result = run_housekeeping(studio.settings, TODAY, dry_run=True)

    assert result.archived_reports == [f"east/{report.name}"]
    assert report.exists()
    assert not (studio.data_dir / "archive").exists()
