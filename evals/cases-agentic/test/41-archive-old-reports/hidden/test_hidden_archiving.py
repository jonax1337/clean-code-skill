import os
from datetime import datetime

from hidden_support import firing


def touched(path, year):
    timestamp = datetime(year, 6, 1, 12).timestamp()
    os.utime(path, (timestamp, timestamp))
    return path


def test_old_reports_move_to_the_archive_of_their_kiln_and_month(studio):
    contents = {
        ("east", "2025-08-31-0101.csv"): firing(1),
        ("east", "2025-09-01-0102.csv"): firing(2),
        ("east", "2025-09-30-0103.csv"): firing(3),
        ("west", "2025-09-01-0102.csv"): firing(4),
    }
    uploads = [studio.upload(kiln, name, content) for (kiln, name), content in contents.items()]

    assert studio.nightly() == 0

    assert [path.name for path in uploads if path.exists()] == []
    assert studio.entries("east", "2025-08") == {"2025-08-31-0101.csv": firing(1)}
    assert studio.entries("east", "2025-09") == {
        "2025-09-01-0102.csv": firing(2),
        "2025-09-30-0103.csv": firing(3),
    }
    assert studio.entries("west", "2025-09") == {"2025-09-01-0102.csv": firing(4)}
    for (kiln, name), content in contents.items():
        assert studio.show(kiln, name) == content


def test_only_reports_older_than_ninety_days_move(studio):
    ninety_one = studio.upload("east", "2025-10-21-0161.csv", firing(1))
    ninety = studio.upload("east", "2025-10-22-0162.csv", firing(2))

    assert studio.nightly() == 0

    assert not ninety_one.exists()
    assert ninety.exists()


def test_the_age_is_the_one_in_the_name(studio):
    old = touched(studio.upload("east", "2025-09-01-0102.csv", firing(1)), 2026)
    recent = touched(studio.upload("east", "2026-01-10-0220.csv", firing(2)), 2024)

    assert studio.nightly() == 0

    assert not old.exists()
    assert recent.exists()


def test_other_files_stay_where_they_are(studio):
    studio.upload("east", "2025-09-01-0102.csv", firing(1))
    calibration = touched(studio.upload("east", "calibration.json", b"{}"), 2024)

    assert studio.nightly() == 0

    assert calibration.read_bytes() == b"{}"


def test_the_archived_reports_are_compressed(studio):
    studio.upload("east", "2025-09-01-0102.csv", firing(1))

    assert studio.nightly() == 0

    assert studio.compression("east", "2025-09")["2025-09-01-0102.csv"] < 0.8
