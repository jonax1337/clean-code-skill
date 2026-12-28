from datetime import date

import pytest

from kilnhouse.billing import Charge, membership_charges, monthly_fee
from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member

MARCH = date(2026, 3, 1)


@pytest.mark.parametrize(
    ("tier", "cents"),
    [
        (CASUAL, 1500),
        (REGULAR, 4200),
        (ASSOCIATE, 6400),
        (RESIDENT, 9500),
    ],
)
def test_monthly_fee(tier, cents):
    assert monthly_fee(tier) == cents


def test_active_members_are_charged_on_the_first():
    members = [
        Member("Zoë Marsh", RESIDENT, date(2024, 9, 1)),
        Member("Ivo Brandt", REGULAR, date(2025, 1, 15), active=False),
    ]

    assert membership_charges(members, date(2026, 3, 17)) == [Charge("Zoë Marsh", RESIDENT, 9500, MARCH)]


def test_members_who_join_during_the_month_are_not_charged_yet():
    assert membership_charges([Member("Ana Reis", CASUAL, date(2026, 3, 2))], MARCH) == []
