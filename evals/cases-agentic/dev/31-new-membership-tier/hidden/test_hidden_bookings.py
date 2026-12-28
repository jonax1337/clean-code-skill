from datetime import timedelta

import pytest
from hidden_support import TODAY, member

from kilnhouse.bookings import Booking, BookingRefused, book_wheel


def open_bookings(count: int) -> list[Booking]:
    return [Booking("Ana Reis", 9, TODAY + timedelta(days=offset)) for offset in range(count)]


def test_an_associate_books_up_to_21_days_ahead():
    last_day = TODAY + timedelta(days=21)

    assert book_wheel(member(), 1, last_day, [], TODAY).day == last_day
    with pytest.raises(BookingRefused):
        book_wheel(member(), 1, last_day + timedelta(days=1), [], TODAY)


def test_an_associate_has_at_most_5_open_bookings():
    assert book_wheel(member(), 1, TODAY, open_bookings(4), TODAY)
    with pytest.raises(BookingRefused):
        book_wheel(member(), 1, TODAY, open_bookings(5), TODAY)
