from datetime import date

from kilnhouse.access import guest_allowance, may_fire_kiln
from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member


def member(tier: str, active: bool = True) -> Member:
    return Member("Ana Reis", tier, date(2025, 1, 1), active)


def test_residents_fire_kilns_and_bring_guests():
    assert may_fire_kiln(member(RESIDENT))
    assert guest_allowance(member(RESIDENT)) == 2


def test_casual_and_regular_members_do_neither():
    for tier in (CASUAL, REGULAR):
        assert not may_fire_kiln(member(tier))
        assert guest_allowance(member(tier)) == 0


def test_associates_fire_kilns_but_bring_no_guests():
    assert may_fire_kiln(member(ASSOCIATE))
    assert guest_allowance(member(ASSOCIATE)) == 0


def test_former_residents_lose_their_access():
    assert not may_fire_kiln(member(RESIDENT, active=False))
    assert guest_allowance(member(RESIDENT, active=False)) == 0
