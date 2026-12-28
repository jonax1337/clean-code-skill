from regattadesk.intake import take_in
from tests.builders import make_entry, make_person, make_regatta


def test_accepted_boats_are_on_the_start_list_by_class_and_sail_number():
    wren = make_entry(**{"class": "Wren"}, sail_number="BEL77", crew=[])
    intake = take_in([wren, make_entry(sail_number="NED9"), make_entry(sail_number="NED412")], make_regatta())

    assert intake.start_list == [
        ("Teal", "NED412", "Mara Lind"),
        ("Teal", "NED9", "Mara Lind"),
        ("Wren", "BEL77", "Mara Lind"),
    ]


def test_the_first_boat_keeps_a_sail_number():
    intake = take_in([make_entry(), make_entry(skipper=make_person(name="Ilse Roon", licence="NL-300100"))], make_regatta())

    assert [item.accepted for item in intake.checked] == [True, False]


def test_a_rejected_boat_does_not_block_its_sail_number():
    intake = take_in([make_entry(paid_cents=0), make_entry()], make_regatta())

    assert [item.accepted for item in intake.checked] == [False, True]
