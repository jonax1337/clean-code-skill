from datetime import date

from tendril.workdays import add_workdays

THURSDAY = date(2025, 3, 6)


def test_same_day():
    assert add_workdays(THURSDAY, 0) == THURSDAY


def test_skips_the_weekend():
    assert add_workdays(THURSDAY, 2) == date(2025, 3, 10)
