from datetime import date

import pytest

from regattadesk.models import ERROR, WARNING
from regattadesk.validation import age_on, validate_entry
from tests.builders import make_entry, make_person, make_regatta


def codes(entry, regatta=None, taken=()):
    return [problem.code for problem in validate_entry(entry, regatta or make_regatta(), taken)]


def test_a_complete_entry_has_no_problems():
    assert validate_entry(make_entry(), make_regatta()) == []


@pytest.mark.parametrize(
    ("day", "age"), [(date(2026, 6, 11), 15), (date(2026, 6, 12), 16), (date(2026, 12, 1), 16)]
)
def test_age_changes_on_the_birthday(day, age):
    assert age_on(day, date(2010, 6, 12)) == age


def test_the_class_is_required():
    assert codes(make_entry(**{"class": None})) == ["class_missing"]


def test_an_unknown_class_is_named():
    [problem] = validate_entry(make_entry(**{"class": "Osprey"}), make_regatta())

    assert problem.code == "class_unknown"
    assert problem.message == "there is no Osprey class at Lakeside Cup"


def test_a_malformed_sail_number_is_an_error():
    assert codes(make_entry(sail_number="412")) == ["sail_number_format"]


def test_a_sail_number_can_only_be_entered_once():
    assert codes(make_entry(), taken={"NED412"}) == ["sail_number_taken"]


def test_a_young_skipper_is_turned_away():
    skipper = make_person(birth_date="2012-01-01", licence="NL-204417")

    [problem] = validate_entry(make_entry(skipper=skipper), make_regatta())

    assert (problem.code, problem.field) == ("too_young", "skipper.birth_date")


def test_the_skipper_needs_a_licence():
    assert codes(make_entry(skipper=make_person(licence=""))) == ["licence_missing"]


def test_a_missing_crew_member_is_an_error():
    assert codes(make_entry(crew=[])) == ["crew_too_small"]


def test_an_expired_certificate_is_an_error():
    certificate = {"number": "T-88", "valid_until": "2026-06-01"}

    assert codes(make_entry(certificate=certificate)) == ["certificate_expired"]


def test_a_late_entry_pays_the_surcharge():
    problems = validate_entry(make_entry(received="2026-06-01"), make_regatta())

    assert [(problem.severity, problem.code) for problem in problems] == [
        (WARNING, "late_entry"),
        (ERROR, "fee_open"),
    ]
    assert problems[1].message == "25.00 of 115.00 still to pay"
