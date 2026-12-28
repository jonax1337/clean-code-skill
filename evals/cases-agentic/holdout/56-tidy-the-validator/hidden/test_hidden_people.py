import pytest
from hidden_support import entry, found, person, regatta

from regattadesk.validation import validate_entry


def test_the_age_of_the_skipper_counts_on_the_first_day():
    assert found(entry(skipper=person("SE-200001", birth_date="2010-07-03"))) == []
    assert found(entry(skipper=person("SE-200001", birth_date="2010-07-04"))) == [
        ("too_young", "skipper.birth_date")
    ]


def test_the_age_of_the_crew_counts_on_the_last_day():
    assert found(entry(crew=[person(birth_date="2014-07-05")])) == []
    assert found(entry(crew=[person(birth_date="2014-07-06")])) == [("too_young", "crew.1.birth_date")]


@pytest.mark.parametrize("birth_date", [None, ""])
def test_a_missing_date_of_birth_is_an_error_for_the_skipper_and_a_warning_for_crew(birth_date):
    raw = entry(skipper=person("SE-200001", birth_date=birth_date), crew=[person(birth_date=birth_date)])

    problems = validate_entry(raw, regatta())

    assert [(problem.severity, problem.field) for problem in problems] == [
        ("error", "skipper.birth_date"),
        ("warning", "crew.1.birth_date"),
    ]


@pytest.mark.parametrize(
    ("level", "expected"), [("club", []), ("championship", [("licence_missing", "crew.1.licence")])]
)
def test_crew_needs_a_licence_at_a_championship_only(level, expected):
    assert found(entry(crew=[person(None)]), level) == expected


@pytest.mark.parametrize("level", ["club", "championship"])
def test_the_skipper_always_needs_a_licence(level):
    assert found(entry(skipper=person(None)), level) == [("licence_missing", "skipper.licence")]


def test_a_name_of_blanks_is_refused_for_the_skipper_only():
    assert found(entry(skipper=person("SE-200001", name="  "))) == [("name_missing", "skipper.name")]
    assert found(entry(crew=[person(name="  ")])) == []


def test_a_malformed_date_of_birth_ends_the_check_of_a_crew_member_but_not_of_the_skipper():
    broken = {"birth_date": "4 April", "licence": "300001"}

    assert found(entry(skipper=person(**broken), crew=[person(**broken)])) == [
        ("birth_date_format", "skipper.birth_date"),
        ("licence_format", "skipper.licence"),
        ("birth_date_format", "crew.1.birth_date"),
    ]


def test_a_licence_is_used_once_per_boat():
    shared = person("SE-300001")

    assert found(entry(skipper=shared, crew=[shared])) == [("licence_repeated", "crew.1.licence")]
    assert found(entry("Heron", crew=[shared, shared])) == [("licence_repeated", "crew.2.licence")]
    assert found(entry("Heron", skipper=shared, crew=[shared, shared])) == [
        ("licence_repeated", "crew.1.licence"),
        ("licence_repeated", "crew.2.licence"),
    ]
