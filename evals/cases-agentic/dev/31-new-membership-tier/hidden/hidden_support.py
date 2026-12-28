from datetime import date

from kilnhouse.members import Member

ASSOCIATE = "associate"
JOINED = date(2025, 1, 1)
TODAY = date(2026, 3, 17)


def member(tier: str = ASSOCIATE, name: str = "Ana Reis", active: bool = True) -> Member:
    return Member(name, tier, JOINED, active)
