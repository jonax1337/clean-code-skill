from datetime import date

from hidden_support import ids, report, section, write_customer

from fuelbook.cards import CardRegister
from fuelbook.models import Assignment


def bought(id: str, day: str):
    return id, f"{day}T08:00", "C-1", "S-1", "diesel", "40.00", "60.00"


def test_rows_out_of_date_order_and_corrections_of_the_same_day(tmp_path):
    cards = [
        ("C-1", "2026-03-20", "VAN-3", "sales"),
        ("C-1", "2026-03-10", "VAN-9", "deliveries"),
        ("C-1", "2026-03-02", "VAN-1", "deliveries"),
        ("C-1", "2026-03-10", "VAN-2", "deliveries"),
    ]
    days = ("2026-03-01", "2026-03-02", "2026-03-09", "2026-03-10", "2026-03-19", "2026-03-20")
    rows = [bought(f"T-{n}", day) for n, day in enumerate(days)]

    text = report(write_customer(tmp_path, rows, cards))

    assert ids(section(text, "Cards without a vehicle")) == ["T-0"]
    assert ids(section(text, "VAN-1")) == ["T-1", "T-2"]
    assert ids(section(text, "VAN-2")) == ["T-3", "T-4"]
    assert ids(section(text, "VAN-3")) == ["T-5"]
    assert "VAN-9" not in text


def test_an_assignment_added_after_a_lookup_counts():
    cards = CardRegister()
    day = date(2026, 3, 10)
    assert cards.assignment_on("C-1", day) is None

    cards.add(Assignment("C-1", date(2026, 3, 1), "VAN-1", "deliveries"))
    assert cards.assignment_on("C-1", day).vehicle == "VAN-1"

    cards.add(Assignment("C-1", date(2026, 3, 10), "VAN-2", "deliveries"))
    assert cards.assignment_on("C-1", day).vehicle == "VAN-2"
    assert cards.assignment_on("C-1", date(2026, 3, 9)).vehicle == "VAN-1"
