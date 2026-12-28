from datetime import date

from fuelbook.cards import CardRegister
from tests.builders import assignment


def test_a_card_belongs_to_the_vehicle_it_is_assigned_to():
    cards = CardRegister()
    cards.add(assignment(card="C-01", vehicle="VAN-1"))
    cards.add(assignment(card="C-02", vehicle="VAN-2"))

    assert cards.assignment_on("C-02", date(2026, 3, 2)).vehicle == "VAN-2"


def test_a_moved_card_belongs_to_the_new_vehicle_from_that_day_on():
    cards = CardRegister()
    cards.add(assignment(since="2026-01-01", vehicle="VAN-1"))
    cards.add(assignment(since="2026-03-10", vehicle="VAN-2"))

    assert cards.assignment_on("C-01", date(2026, 3, 9)).vehicle == "VAN-1"
    assert cards.assignment_on("C-01", date(2026, 3, 10)).vehicle == "VAN-2"


def test_a_card_has_no_assignment_before_its_first_day_or_when_unknown():
    cards = CardRegister()
    cards.add(assignment(since="2026-03-10"))

    assert cards.assignment_on("C-01", date(2026, 3, 9)) is None
    assert cards.assignment_on("C-99", date(2026, 3, 10)) is None


def test_assignments_count_by_their_day_and_not_by_their_place_in_the_file():
    cards = CardRegister()
    cards.add(assignment(since="2026-03-10", vehicle="VAN-2"))
    cards.add(assignment(since="2026-01-01", vehicle="VAN-1"))

    assert cards.assignment_on("C-01", date(2026, 3, 9)).vehicle == "VAN-1"
    assert cards.assignment_on("C-01", date(2026, 3, 10)).vehicle == "VAN-2"


def test_a_later_row_for_the_same_day_corrects_the_earlier_one_even_after_a_lookup():
    cards = CardRegister()
    cards.add(assignment(since="2026-03-10", vehicle="VAN-2"))
    assert cards.assignment_on("C-01", date(2026, 3, 10)).vehicle == "VAN-2"

    cards.add(assignment(since="2026-03-10", vehicle="VAN-3"))

    assert cards.assignment_on("C-01", date(2026, 3, 10)).vehicle == "VAN-3"
