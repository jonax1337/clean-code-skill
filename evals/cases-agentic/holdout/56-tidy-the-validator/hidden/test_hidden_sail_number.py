import copy

from hidden_support import entry, found, regatta

from regattadesk.intake import take_in
from regattadesk.report import render_report
from regattadesk.validation import validate_entry


def test_the_entry_carries_the_normal_form_afterwards():
    raw = entry(sail_number="swe 31")

    assert validate_entry(raw, regatta()) == []
    assert raw == entry(sail_number="SWE31")


def test_the_normal_form_is_compared_with_the_start_list():
    assert found(entry(sail_number="swe 31"), taken={"SWE31"}) == [("sail_number_taken", "sail_number")]


def test_the_same_boat_cannot_be_entered_twice_in_two_spellings():
    intake = take_in([entry(sail_number="swe 31"), entry(sail_number="SWE 31")], regatta())

    assert [item.accepted for item in intake.checked] == [True, False]
    assert intake.start_list == [("Teal", "SWE31", "Runa Holt")]
    assert "ok  SWE31, Runa Holt" in render_report(intake, regatta())


def test_an_entry_without_a_known_class_is_left_as_it_was():
    for class_name in (None, "Osprey"):
        raw = {**entry(sail_number="swe 31"), "class": class_name}
        before = copy.deepcopy(raw)

        assert len(validate_entry(raw, regatta())) == 1
        assert raw == before
