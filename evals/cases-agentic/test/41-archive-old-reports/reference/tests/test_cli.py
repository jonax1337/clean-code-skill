import os
from datetime import datetime

from kilnlog.cli import main
from tests.conftest import REPORT


def test_show_prints_an_archived_report(studio, capsys):
    studio.archive("east", "2025-08", {"2025-08-03-0101.csv": REPORT})

    assert main(["--config", str(studio.config), "show", "east", "2025-08-03-0101.csv"]) == 0

    assert capsys.readouterr().out == REPORT.decode()


def test_show_fails_for_an_unknown_report(studio, capsys):
    assert main(["--config", str(studio.config), "show", "east", "2025-08-03-0101.csv"]) == 1

    assert "no report 2025-08-03-0101.csv for kiln east" in capsys.readouterr().err


def test_energy_adds_up_uploaded_and_archived_reports(studio, capsys):
    studio.archive("east", "2025-08", {"2025-08-03-0101.csv": REPORT})
    studio.upload("east", "2025-08-19-0107.csv")

    assert main(["--config", str(studio.config), "energy", "east", "2025-08"]) == 0

    assert "total  24.0 kWh" in capsys.readouterr().out


def test_nightly_uses_the_given_date(studio, capsys):
    upload = studio.upload("east", "2026-01-10-0220.csv.part")
    timestamp = datetime(2026, 1, 10, 12).timestamp()
    os.utime(upload, (timestamp, timestamp))

    assert main(["--config", str(studio.config), "nightly", "--date", "2026-01-12"]) == 0
    assert upload.exists()

    assert main(["--config", str(studio.config), "nightly", "--date", "2026-01-13"]) == 0
    assert not upload.exists()
    assert "removed unfinished upload east/2026-01-10-0220.csv.part" in capsys.readouterr().out


def test_nightly_lists_archived_reports_and_show_still_finds_them(studio, capsys):
    studio.upload("east", "2025-08-03-0101.csv")

    assert main(["--config", str(studio.config), "nightly", "--date", "2026-01-12"]) == 0
    assert "archived east/2025-08-03-0101.csv" in capsys.readouterr().out

    assert main(["--config", str(studio.config), "show", "east", "2025-08-03-0101.csv"]) == 0
    assert capsys.readouterr().out == REPORT.decode()
