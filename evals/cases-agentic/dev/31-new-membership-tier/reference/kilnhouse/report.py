from kilnhouse.billing import monthly_fee
from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member
from kilnhouse.money import format_amount

# The committee reads the report from the most expensive membership down.
SECTIONS = [RESIDENT, ASSOCIATE, REGULAR, CASUAL]


def membership_report(members: list[Member]) -> str:
    """Active members and monthly income per membership, with a total; memberships nobody has are left out."""
    lines = [_line("membership", "members", "income")]
    total_members = total_cents = 0
    for tier in SECTIONS:
        count = sum(1 for member in members if member.active and member.tier == tier)
        if count == 0:
            continue
        cents = count * monthly_fee(tier)
        lines.append(_line(tier, str(count), format_amount(cents)))
        total_members += count
        total_cents += cents
    lines.append(_line("total", str(total_members), format_amount(total_cents)))
    return "\n".join(lines) + "\n"


def _line(label: str, count: str, income: str) -> str:
    return f"{label:<12}{count:>8}{income:>12}"
