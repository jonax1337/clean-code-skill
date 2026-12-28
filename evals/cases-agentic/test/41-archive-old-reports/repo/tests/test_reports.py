from datetime import date

import pytest

from kilnlog.errors import InvalidReport
from kilnlog.reports import ReportId, energy_kwh, parse_samples
from tests.conftest import REPORT


def test_a_report_name_carries_the_day_and_the_firing_number():
    report = ReportId.from_name("2026-01-14-0231.csv")

    assert report == ReportId(date(2026, 1, 14), 231)
    assert report.name == "2026-01-14-0231.csv"
    assert report.month == "2026-01"


@pytest.mark.parametrize("name", ["2026-01-14-0231.csv.part", "2026-02-30-0001.csv", "notes.txt", "x/2026.csv"])
def test_other_names_are_not_reports(name):
    assert ReportId.from_name(name) is None


def test_energy_applies_each_power_reading_until_the_next_one():
    assert energy_kwh(parse_samples(REPORT)) == pytest.approx(12.0)


def test_content_that_is_no_report_is_rejected():
    with pytest.raises(InvalidReport):
        parse_samples(b"minute,temperature_c\n0,20\n")
