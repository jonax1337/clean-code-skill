from datetime import date

import pytest

from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member
from kilnhouse.plans import PlanChange, plan_change

JOINED = date(2025, 1, 1)


def test_an_upgrade_starts_today():
    change = plan_change(Member("Ana Reis", REGULAR, JOINED), RESIDENT, date(2026, 3, 17))

    assert change == PlanChange("Ana Reis", RESIDENT, date(2026, 3, 17), 9500)


@pytest.mark.parametrize(
    ("today", "effective"),
    [(date(2026, 3, 17), date(2026, 4, 1)), (date(2026, 12, 5), date(2027, 1, 1))],
)
def test_a_downgrade_starts_next_month(today, effective):
    change = plan_change(Member("Ana Reis", REGULAR, JOINED), CASUAL, today)

    assert change.effective == effective


@pytest.mark.parametrize(
    ("old", "new", "effective"),
    [
        (CASUAL, ASSOCIATE, date(2026, 3, 17)),
        (REGULAR, ASSOCIATE, date(2026, 3, 17)),
        (ASSOCIATE, RESIDENT, date(2026, 3, 17)),
        (RESIDENT, ASSOCIATE, date(2026, 4, 1)),
        (ASSOCIATE, REGULAR, date(2026, 4, 1)),
        (ASSOCIATE, CASUAL, date(2026, 4, 1)),
    ],
)
def test_associate_ranks_between_regular_and_resident(old, new, effective):
    change = plan_change(Member("Ana Reis", old, JOINED), new, date(2026, 3, 17))

    assert change.effective == effective


def test_changing_to_the_same_tier_is_an_error():
    with pytest.raises(ValueError, match="already"):
        plan_change(Member("Ana Reis", REGULAR, JOINED), REGULAR, date(2026, 3, 17))
