import pytest

from kilnlog.errors import ArchiveError, ReportNotFound
from kilnlog.reports import ReportId
from kilnlog.store import ReportStore

FIRST = ReportId.from_name("2025-08-03-0101.csv")
SECOND = ReportId.from_name("2025-08-19-0107.csv")


def test_a_month_combines_uploads_and_the_archive(studio):
    studio.archive("east", "2025-08", {FIRST.name: b"1", "notes.txt": b"cone 6 slumped"})
    studio.upload("east", SECOND.name, b"2")
    studio.upload("east", "2025-09-01-0110.csv")

    store = ReportStore(studio.data_dir)

    assert store.reports_of_month("east", "2025-08") == [FIRST, SECOND]
    assert store.read("east", FIRST) == b"1"
    assert store.read("east", SECOND) == b"2"


def test_an_uploaded_report_takes_precedence_over_the_archived_one(studio):
    studio.archive("east", "2025-08", {FIRST.name: b"wrong"})
    studio.upload("east", FIRST.name, b"corrected")

    store = ReportStore(studio.data_dir)

    assert store.reports_of_month("east", "2025-08") == [FIRST]
    assert store.read("east", FIRST) == b"corrected"


def test_a_report_that_is_nowhere_is_an_error(studio):
    studio.upload("east", SECOND.name)

    with pytest.raises(ReportNotFound):
        ReportStore(studio.data_dir).read("east", FIRST)


def test_a_damaged_archive_is_an_error(studio):
    studio.archive("east", "2025-08", {}).write_bytes(b"not a zip file")

    with pytest.raises(ArchiveError):
        ReportStore(studio.data_dir).reports_of_month("east", "2025-08")
