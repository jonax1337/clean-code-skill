from regattadesk.intake import take_in
from regattadesk.letters import render_letter
from regattadesk.report import render_report
from tests.builders import make_entry, make_regatta


def test_the_report_lists_the_problems_under_each_entry():
    regatta = make_regatta()
    intake = take_in([make_entry(), make_entry(sail_number="NED9", crew=[])], regatta)

    assert render_report(intake, regatta) == (
        "Lakeside Cup: 1 of 2 entries accepted\n"
        "\n"
        "ok  NED412, Mara Lind\n"
        "NOT NED9, Mara Lind\n"
        "      error: a Teal is sailed by 2, only 1 entered [crew]\n"
        "\n"
        "Start list\n"
        "  Teal       NED412    Mara Lind\n"
    )


def test_an_accepted_skipper_is_told_the_start_date():
    regatta = make_regatta()
    [item] = take_in([make_entry()], regatta).checked

    assert "your boat NED412 is on the start list of Lakeside Cup" in render_letter(item, regatta)
    assert "Racing starts on 2026-06-12." in render_letter(item, regatta)


def test_a_rejected_skipper_is_told_what_to_correct():
    regatta = make_regatta()
    [item] = take_in([make_entry(sail_number=None)], regatta).checked

    assert "yet: the sail number is missing. Please correct the form." in render_letter(item, regatta)
