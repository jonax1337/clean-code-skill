from dataclasses import dataclass
from datetime import date, timedelta

from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member

DEFAULT_WINDOW_DAYS = 3
WINDOW_DAYS = {
    REGULAR: 14,
    ASSOCIATE: 21,
    RESIDENT: 28,
}


class BookingRefused(Exception):
    pass


@dataclass(frozen=True)
class Booking:
    member: str
    wheel: int
    day: date


def booking_window(tier: str) -> timedelta:
    return timedelta(days=WINDOW_DAYS.get(tier, DEFAULT_WINDOW_DAYS))


def open_booking_limit(tier: str) -> int:
    if tier == CASUAL:
        return 1
    if tier == REGULAR:
        return 3
    if tier == ASSOCIATE:
        return 5
    return 8


def book_wheel(member: Member, wheel: int, day: date, bookings: list[Booking], today: date) -> Booking:
    """Return the new booking, or raise BookingRefused with a reason the front desk can read out."""
    if not member.active:
        raise BookingRefused(f"{member.name} is no longer a member")
    if day < today:
        raise BookingRefused(f"{day} is in the past")
    window = booking_window(member.tier)
    if day > today + window:
        raise BookingRefused(f"{member.name} can book at most {window.days} days ahead")
    if any(booking.wheel == wheel and booking.day == day for booking in bookings):
        raise BookingRefused(f"wheel {wheel} is taken on {day}")
    open_count = sum(1 for booking in bookings if booking.member == member.name and booking.day >= today)
    limit = open_booking_limit(member.tier)
    if open_count >= limit:
        raise BookingRefused(f"{member.name} already has {limit} open bookings")
    return Booking(member.name, wheel, day)
