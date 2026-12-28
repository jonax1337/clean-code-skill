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


def test_the_sail_number_in_the_entry_is_put_into_its_normal_form():
    entry = make_entry(sail_number="ned 412")

    assert codes(entry, taken={"NED412"}) == ["sail_number_taken"]
    assert entry["sail_number"] == "NED412"


def test_problems_come_in_the_order_of_the_form():
    entry = make_entry(
        sail_number="",
        skipper=make_person(birth_date="soon", licence="12"),
        contact=None,
        crew=[make_person(name=None), make_person(birth_date=None, licence="34")],
        certificate=None,
        received="2026-06-01",
        paid_cents=0,
    )

    assert [(problem.code, problem.field) for problem in validate_entry(entry, make_regatta())] == [
        ("sail_number_missing", "sail_number"),
        ("birth_date_format", "skipper.birth_date"),
        ("licence_format", "skipper.licence"),
        ("contact_missing", "contact"),
        ("crew_too_big", "crew"),
        ("name_missing", "crew.1.name"),
        ("birth_date_missing", "crew.2.birth_date"),
        ("licence_format", "crew.2.licence"),
        ("certificate_missing", "certificate"),
        ("late_entry", "received"),
    ]


def test_a_blank_name_counts_as_missing_for_the_skipper_only():
    assert codes(make_entry(skipper=make_person(name=" "), crew=[make_person(name=" ")])) == ["name_missing"]


def test_an_email_address_alone_is_only_a_warning():
    [problem] = validate_entry(make_entry(contact={"email": "mara@example.org"}), make_regatta())

    assert (problem.severity, problem.code) == (WARNING, "phone_missing")


def test_the_skipper_must_be_old_enough_on_the_first_day():
    assert codes(make_entry(skipper=make_person(birth_date="2010-06-12", licence="NL-204417"))) == []
    assert codes(make_entry(skipper=make_person(birth_date="2010-06-13", licence="NL-204417"))) == ["too_young"]


def test_crew_must_be_old_enough_by_the_last_day():
    assert codes(make_entry(crew=[make_person(birth_date="2014-06-14")])) == []
    assert codes(make_entry(crew=[make_person(birth_date="2014-06-15")])) == ["too_young"]


def test_crew_without_a_date_of_birth_is_only_a_warning():
    [problem] = validate_entry(make_entry(crew=[make_person(birth_date=None)]), make_regatta())

    assert (problem.severity, problem.code) == (WARNING, "birth_date_missing")


def test_the_licence_of_crew_with_a_malformed_date_of_birth_is_not_looked_at():
    assert codes(make_entry(crew=[make_person(birth_date="soon", licence="12")])) == ["birth_date_format"]


@pytest.mark.parametrize(("level", "expected"), [("club", []), ("championship", ["licence_missing"])])
def test_crew_needs_a_licence_at_a_championship_only(level, expected):
    assert codes(make_entry(crew=[make_person(licence=None)]), make_regatta(level=level)) == expected


def test_a_licence_can_only_be_used_once_on_a_boat():
    skipper, twin = make_person(name="Mara Lind"), make_person()

    assert codes(make_entry(skipper=skipper, crew=[twin])) == ["licence_repeated"]
    assert codes(make_entry(skipper=make_person(name=""), crew=[twin])) == ["name_missing"]


@pytest.mark.parametrize(
    ("weight", "expected"), [(80, []), (81, ["too_heavy"]), (0, []), (None, ["weight_missing"])]
)
def test_the_crew_weight_is_limited_in_some_classes(weight, expected):
    crew = [make_person(weight_kg=80), make_person(licence=None, weight_kg=80)]
    entry = make_entry(**{"class": "Heron"}, skipper=make_person(licence="NL-204417", weight_kg=weight), crew=crew)

    assert codes(entry) == expected


JUNIOR = {"birth_date": "2008-01-15"}


@pytest.mark.parametrize(
    ("crew_birth_date", "received", "due"),
    [
        ("2009-05-05", "2026-05-02", 4500),
        ("2009-05-05", "2026-06-01", 7000),
        ("1994-11-02", "2026-05-02", 9000),
        (None, "2026-05-02", 9000),
    ],
)
def test_only_an_all_junior_boat_pays_half_the_fee(crew_birth_date, received, due):
    entry = make_entry(
        skipper=make_person(licence="NL-204417", **JUNIOR),
        crew=[make_person(birth_date=crew_birth_date)],
        received=received,
        paid_cents=due,
    )
    fee_codes = {"fee_open", "fee_overpaid"}

    assert fee_codes.isdisjoint(codes(entry))
    assert "fee_open" in codes({**entry, "paid_cents": due - 1})


def test_the_fee_is_not_looked_at_while_there_are_errors():
    assert codes(make_entry(crew=[], paid_cents=0)) == ["crew_too_small"]


def test_an_overpaid_fee_is_only_a_warning():
    [problem] = validate_entry(make_entry(paid_cents=9950), make_regatta())

    assert (problem.severity, problem.message) == (WARNING, "9.50 too much paid, refund at registration")
