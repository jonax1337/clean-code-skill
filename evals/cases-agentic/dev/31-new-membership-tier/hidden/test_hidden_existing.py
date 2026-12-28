from datetime import date, timedelta

import pytest
from hidden_support import TODAY, member

from kilnhouse.access import guest_allowance, may_fire_kiln
from kilnhouse.billing import membership_charges, monthly_fee
from kilnhouse.bookings import Booking, BookingRefused, book_wheel
from kilnhouse.ledger import export_ledger
from kilnhouse.members import Member
from kilnhouse.plans import plan_change
from kilnhouse.sheet import read_sheet

# tier, fee, days ahead, open bookings, fires kilns, guests, account
TIERS = [
    ("casual", 1500, 3, 1, False, 0, "4010"),
    ("regular", 4200, 14, 3, False, 0, "4020"),
    ("resident", 9500, 28, 8, True, 2, "4030"),
]


@pytest.mark.parametrize(("tier", "fee", "days", "limit", "fires", "guests", "account"), TIERS)
def test_the_other_memberships_keep_their_properties(tier, fee, days, limit, fires, guests, account):
    person = member(tier)
    last_day = TODAY + timedelta(days=days)
    bookings = [Booking(person.name, 9, TODAY + timedelta(days=offset)) for offset in range(limit)]

    assert monthly_fee(tier) == fee
    assert may_fire_kiln(person) is fires
    assert guest_allowance(person) == guests
    assert account in export_ledger(membership_charges([person], TODAY))
    assert book_wheel(person, 1, last_day, bookings[1:], TODAY).day == last_day
    with pytest.raises(BookingRefused):
        book_wheel(person, 1, last_day + timedelta(days=1), [], TODAY)
    with pytest.raises(BookingRefused):
        book_wheel(person, 1, TODAY, bookings, TODAY)


@pytest.mark.parametrize(
    ("old", "new", "starts_today"),
    [
        ("casual", "regular", True),
        ("casual", "resident", True),
        ("regular", "resident", True),
        ("resident", "regular", False),
        ("resident", "casual", False),
        ("regular", "casual", False),
    ],
)
def test_the_other_changes_start_when_they_did(old, new, starts_today):
    expected = TODAY if starts_today else date(2026, 4, 1)

    assert plan_change(member(old), new, TODAY).effective == expected


def test_notes_in_the_sheet_still_mean_casual():
    (person,) = read_sheet("Name,Membership,Joined,Status\nAna Reis,not sure yet,2026-03-01,ok\n")

    assert person.tier == "casual"


def test_unknown_tiers_are_still_rejected():
    with pytest.raises(ValueError):
        Member("Ana Reis", "platinum", TODAY)
