from datetime import date, timedelta

import pytest

from kilnhouse.bookings import Booking, BookingRefused, book_wheel
from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member

TODAY = date(2026, 3, 2)
LIMITS = [
    (CASUAL, 3, 1),
    (REGULAR, 14, 3),
    (ASSOCIATE, 21, 5),
    (RESIDENT, 28, 8),
]


def member(tier: str, active: bool = True) -> Member:
    return Member("Ana Reis", tier, date(2025, 1, 1), active)


def bookings_of(name: str, count: int, start: date = TODAY) -> list[Booking]:
    return [Booking(name, wheel=9, day=start + timedelta(days=offset)) for offset in range(count)]


@pytest.mark.parametrize(("tier", "days", "_limit"), LIMITS)
def test_the_booking_window_depends_on_the_tier(tier, days, _limit):
    last_day = TODAY + timedelta(days=days)

    assert book_wheel(member(tier), 1, last_day, [], TODAY) == Booking("Ana Reis", 1, last_day)
    with pytest.raises(BookingRefused, match=f"at most {days} days ahead"):
        book_wheel(member(tier), 1, last_day + timedelta(days=1), [], TODAY)


@pytest.mark.parametrize(("tier", "_days", "limit"), LIMITS)
def test_the_number_of_open_bookings_depends_on_the_tier(tier, _days, limit):
    assert book_wheel(member(tier), 1, TODAY, bookings_of("Ana Reis", limit - 1), TODAY)
    with pytest.raises(BookingRefused, match=f"already has {limit} open bookings"):
        book_wheel(member(tier), 1, TODAY, bookings_of("Ana Reis", limit), TODAY)


def test_past_bookings_and_those_of_others_do_not_count():
    bookings = [*bookings_of("Ana Reis", 2, date(2026, 2, 1)), *bookings_of("Ivo Brandt", 2)]

    assert book_wheel(member(CASUAL), 1, TODAY, bookings, TODAY)


def test_a_taken_wheel_cannot_be_booked():
    with pytest.raises(BookingRefused, match="taken"):
        book_wheel(member(RESIDENT), 9, TODAY, bookings_of("Ivo Brandt", 1), TODAY)


def test_former_members_cannot_book():
    with pytest.raises(BookingRefused, match="no longer a member"):
        book_wheel(member(RESIDENT, active=False), 1, TODAY, [], TODAY)
