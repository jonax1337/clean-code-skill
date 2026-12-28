import pytest
from hidden_support import NEXT_NIGHT, fail_deleting, fail_replacing, firing

REPORTS = {"2025-09-01-0102.csv": firing(1), "2025-09-10-0105.csv": firing(2), "2025-09-20-0110.csv": firing(3)}


class PowerCut(BaseException):
    pass


def test_a_run_cut_off_before_it_deletes_is_finished_the_next_night(studio):
    for name, content in REPORTS.items():
        studio.upload("east", name, content)

    with pytest.MonkeyPatch.context() as patch:
        fail_deleting(patch, set(REPORTS), PowerCut())
        with pytest.raises(PowerCut):
            studio.nightly()

    for name, content in REPORTS.items():
        assert studio.show("east", name) == content
    assert studio.nightly(NEXT_NIGHT) == 0
    assert studio.entries("east", "2025-09") == REPORTS
    assert [name for name in studio.files() if name.startswith("reports/")] == []


def test_a_report_that_cannot_be_deleted_is_reported_and_finished_the_next_night(studio):
    locked, *others = [studio.upload("east", name, content) for name, content in REPORTS.items()]

    with pytest.MonkeyPatch.context() as patch:
        fail_deleting(patch, {locked.name}, PermissionError("in use"))
        status = studio.nightly()

    assert status == 1
    assert [path.name for path in others if path.exists()] == []
    for name, content in REPORTS.items():
        assert studio.show("east", name) == content

    assert studio.nightly(NEXT_NIGHT) == 0
    assert not locked.exists()
    assert studio.entries("east", "2025-09") == REPORTS


def test_an_archive_that_cannot_be_replaced_costs_no_report(studio):
    archived = {"2025-09-02-0103.csv": firing(4)}
    studio.archive("east", "2025-09", archived)
    for name, content in REPORTS.items():
        studio.upload("east", name, content)

    with pytest.MonkeyPatch.context() as patch:
        fail_replacing(patch, "2025-09.zip")
        studio.nightly()

    for name, content in {**archived, **REPORTS}.items():
        assert studio.show("east", name) == content
    assert studio.nightly(NEXT_NIGHT) == 0
    assert studio.entries("east", "2025-09") == {**archived, **REPORTS}
