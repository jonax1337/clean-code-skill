from dataclasses import dataclass
from datetime import date

from kilnhouse.billing import monthly_fee
from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member

UPGRADES = {
    (CASUAL, REGULAR),
    (CASUAL, ASSOCIATE),
    (CASUAL, RESIDENT),
    (REGULAR, ASSOCIATE),
    (REGULAR, RESIDENT),
    (ASSOCIATE, RESIDENT),
}


@dataclass(frozen=True)
class PlanChange:
    member: str
    new_tier: str
    effective: date
    new_fee_cents: int


def plan_change(member: Member, new_tier: str, today: date) -> PlanChange:
    """Upgrades start today; everything else starts when the month that is already paid for ends."""
    if new_tier == member.tier:
        raise ValueError(f"{member.name} already has a {new_tier} membership")
    effective = today if (member.tier, new_tier) in UPGRADES else _first_of_next_month(today)
    return PlanChange(member.name, new_tier, effective, monthly_fee(new_tier))


def _first_of_next_month(day: date) -> date:
    if day.month == 12:
        return date(day.year + 1, 1, 1)
    return date(day.year, day.month + 1, 1)
