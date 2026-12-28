from decimal import Decimal

from fuelbook.cards import CardRegister
from fuelbook.discounts import DiscountTable
from fuelbook.loader import Customer
from fuelbook.models import Month
from fuelbook.report import build_report
from tests.builders import assignment, rule, transaction

MARCH = Month(2026, 3)


def customer(transactions, assignments, rules=()) -> Customer:
    cards = CardRegister()
    for entry in assignments:
        cards.add(entry)
    return Customer(list(transactions), cards, DiscountTable(rules))


def test_only_transactions_of_the_month_are_reported():
    transactions = [
        transaction("T-1", "2026-02-28T23:30"),
        transaction("T-2", "2026-03-01T00:00"),
        transaction("T-3", "2026-04-01T00:00"),
    ]

    report = build_report(customer(transactions, [assignment()]), MARCH)

    assert [line.transaction.id for section in report.sections for line in section.lines] == ["T-2"]


def test_vehicles_are_sorted_and_their_lines_are_in_time_order():
    transactions = [
        transaction("T-1", "2026-03-09T08:00", card="C-02"),
        transaction("T-2", "2026-03-05T08:00", card="C-01"),
        transaction("T-3", "2026-03-02T08:00", card="C-02"),
    ]
    cards = [assignment("C-01", vehicle="VAN-1"), assignment("C-02", vehicle="CAR-1")]

    report = build_report(customer(transactions, cards), MARCH)

    assert [(s.vehicle, [line.transaction.id for line in s.lines]) for s in report.sections] == [
        ("CAR-1", ["T-3", "T-1"]),
        ("VAN-1", ["T-2"]),
    ]


def test_the_discount_is_rounded_per_transaction():
    transactions = [
        transaction("T-1", "2026-03-02T08:00", amount="10.10"),
        transaction("T-2", "2026-03-03T08:00", amount="10.10"),
    ]

    report = build_report(customer(transactions, [assignment()], [rule(percent="2.5")]), MARCH)

    assert [line.discount for line in report.sections[0].lines] == [Decimal("0.25"), Decimal("0.25")]
    assert report.sections[0].net == Decimal("19.70")


def test_net_amounts_are_added_up_per_cost_centre():
    transactions = [transaction(f"T-{number}", card=f"C-0{number}") for number in (1, 2, 3)]
    cards = [
        assignment("C-01", vehicle="VAN-1", cost_centre="sales"),
        assignment("C-02", vehicle="VAN-2", cost_centre="deliveries"),
        assignment("C-03", vehicle="VAN-3", cost_centre="sales"),
    ]

    report = build_report(customer(transactions, cards), MARCH)

    assert list(report.cost_centres.items()) == [
        ("deliveries", Decimal("60.00")),
        ("sales", Decimal("120.00")),
    ]


def test_transactions_of_unknown_cards_are_listed_separately():
    report = build_report(customer([transaction("T-1", card="C-99")], [assignment()]), MARCH)

    assert report.sections == []
    assert [entry.id for entry in report.unassigned] == ["T-1"]


def test_a_repeat_of_a_transaction_from_the_previous_month_is_not_billed():
    transactions = [transaction("T-1", "2026-02-28T23:55"), transaction("T-2", "2026-03-01T00:02")]

    report = build_report(customer(transactions, [assignment()]), MARCH)

    assert report.sections == []
    assert report.repeat_count == 1
