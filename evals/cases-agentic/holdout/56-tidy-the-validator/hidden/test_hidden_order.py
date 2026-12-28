from hidden_support import entry, found, person, regatta

from regattadesk.intake import take_in
from regattadesk.letters import render_letter


def test_problems_are_reported_in_the_order_of_the_form():
    raw = entry(
        "Heron",
        sail_number=None,
        skipper=person("7", birth_date="2010-01-01", weight_kg=None),
        contact={},
        crew=[person("8", birth_date=None), person(name=""), person("9", birth_date="2020-01-01")],
        received="2026-06-20",
    )

    assert found(raw) == [
        ("sail_number_missing", "sail_number"),
        ("too_young", "skipper.birth_date"),
        ("licence_format", "skipper.licence"),
        ("contact_missing", "contact"),
        ("crew_too_big", "crew"),
        ("birth_date_missing", "crew.1.birth_date"),
        ("licence_format", "crew.1.licence"),
        ("name_missing", "crew.2.name"),
        ("too_young", "crew.3.birth_date"),
        ("licence_format", "crew.3.licence"),
        ("weight_missing", "crew"),
        ("late_entry", "received"),
    ]


def test_the_letter_asks_for_the_same_correction_as_before():
    [item] = take_in([entry(contact={}, crew=[person("9")], certificate=None)], regatta()).checked

    assert "yet: a phone number or an email address is needed." in render_letter(item, regatta())


def test_the_crew_weight_comes_before_the_certificate():
    assert found(entry("Dory", certificate=None)) == [
        ("too_heavy", "crew"),
        ("certificate_missing", "certificate"),
    ]
