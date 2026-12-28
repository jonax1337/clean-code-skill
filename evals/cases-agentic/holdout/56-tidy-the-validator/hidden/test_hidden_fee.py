import pytest
from hidden_support import as_tuples, entry, found, person, regatta

from regattadesk.validation import validate_entry

TEEN = "2009-01-20"


@pytest.mark.parametrize(
    "broken",
    [
        {"sail_number": "31"},
        {"crew": []},
        {"certificate": None},
        {"contact": None},
        {"skipper": person("SE-200001", birth_date=None)},
    ],
    ids=["sail number", "crew", "certificate", "contact", "skipper"],
)
def test_the_fee_is_left_alone_while_the_entry_has_errors(broken):
    assert not {"fee_open", "fee_overpaid"} & {code for code, _ in found(entry(**broken, paid_cents=0))}


def test_warnings_do_not_keep_the_fee_from_being_checked():
    raw = entry(contact={"email": "runa@example.org"}, received="2026-06-16")

    assert as_tuples(validate_entry(raw, regatta())) == [
        ("warning", "phone_missing", "contact.phone", "no phone number, only an email address"),
        ("warning", "late_entry", "received", "received after the deadline on 2026-06-15"),
        ("error", "fee_open", "paid_cents", "15.00 of 95.00 still to pay"),
    ]


@pytest.mark.parametrize(
    ("skipper_born", "crew_born", "received", "due"),
    [
        (TEEN, TEEN, "2026-06-15", 4000),
        (TEEN, TEEN, "2026-06-16", 5500),
        (TEEN, "1990-04-04", "2026-06-15", 8000),
        (TEEN, None, "2026-06-15", 8000),
        ("2007-07-03", TEEN, "2026-06-15", 8000),
        ("2007-07-04", TEEN, "2026-06-15", 4000),
        ("2007-07-05", "2007-07-05", "2026-06-15", 4000),
    ],
)
def test_what_is_due(skipper_born, crew_born, received, due):
    def fee_problems(paid):
        raw = entry(
            skipper=person("SE-200001", birth_date=skipper_born),
            crew=[person(birth_date=crew_born)],
            received=received,
            paid_cents=paid,
        )
        return [code for code, field in found(raw) if field == "paid_cents"]

    assert fee_problems(due) == []
    assert fee_problems(due - 1) == ["fee_open"]
    assert fee_problems(due + 1) == ["fee_overpaid"]


def test_half_of_an_odd_fee_is_rounded_down():
    raw = entry(skipper=person("SE-200001", birth_date=TEEN), crew=[person(birth_date=TEEN)], paid_cents=4000)

    assert validate_entry(raw, regatta(fee_cents=8001)) == []
