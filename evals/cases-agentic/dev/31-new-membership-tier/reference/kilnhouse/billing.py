from dataclasses import dataclass
from datetime import date

from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member

MONTHLY_FEE_CENTS = {
    CASUAL: 1500,
    REGULAR: 4200,
    ASSOCIATE: 6400,
    RESIDENT: 9500,
}


@dataclass(frozen=True)
class Charge:
    """Something a member pays for: the tier for a monthly fee, or the name of a shop item."""

    member: str
    item: str
    cents: int
    day: date


def monthly_fee(tier: str) -> int:
    return MONTHLY_FEE_CENTS[tier]


def membership_charges(members: list[Member], month: date) -> list[Charge]:
    """The fees due on the first of the month, one per active member who had joined by then."""
    due = month.replace(day=1)
    return [
        Charge(member.name, member.tier, monthly_fee(member.tier), due)
        for member in members
        if member.active and member.joined <= due
    ]
