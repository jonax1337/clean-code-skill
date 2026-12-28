from kilnhouse.members import ASSOCIATE, RESIDENT, Member

KILN_TIERS = {ASSOCIATE, RESIDENT}
RESIDENT_GUESTS = 2


def may_fire_kiln(member: Member) -> bool:
    """Whether the member may fire a kiln without a studio assistant present."""
    return member.active and member.tier in KILN_TIERS


def guest_allowance(member: Member) -> int:
    """How many guests the member may bring per visit."""
    if member.active and member.tier == RESIDENT:
        return RESIDENT_GUESTS
    return 0
