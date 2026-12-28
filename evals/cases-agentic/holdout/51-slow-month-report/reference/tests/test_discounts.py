from datetime import date
from decimal import Decimal

from fuelbook.discounts import DiscountTable
from tests.builders import rule

DAY = date(2026, 3, 2)


def test_a_rule_applies_to_its_site_and_product():
    table = DiscountTable([rule(site="S-1", product="diesel", percent="4")])

    assert table.percent_for("S-1", "diesel", DAY) == Decimal(4)
    assert table.percent_for("S-2", "diesel", DAY) == 0
    assert table.percent_for("S-1", "petrol", DAY) == 0


def test_a_rule_for_any_site_covers_what_the_rules_above_leave_open():
    table = DiscountTable(
        [rule(site="S-1", product="diesel", percent="4"), rule(site="*", product="diesel", percent="1")]
    )

    assert table.percent_for("S-1", "diesel", DAY) == Decimal(4)
    assert table.percent_for("S-2", "diesel", DAY) == Decimal(1)


def test_a_rule_applies_from_its_first_to_its_last_day():
    table = DiscountTable([rule(first_day="2026-03-02", last_day="2026-03-03", percent="4")])

    percents = [table.percent_for("S-1", "diesel", date(2026, 3, day)) for day in (1, 2, 3, 4)]

    assert percents == [0, 4, 4, 0]


def test_a_general_rule_above_a_specific_one_wins():
    table = DiscountTable(
        [
            rule(site="*", product="diesel", last_day="2026-03-02", percent="1"),
            rule(site="S-1", product="*", percent="3"),
            rule(site="S-1", product="diesel", percent="4"),
        ]
    )

    assert table.percent_for("S-1", "diesel", date(2026, 3, 2)) == Decimal(1)
    assert table.percent_for("S-1", "diesel", date(2026, 3, 3)) == Decimal(3)
