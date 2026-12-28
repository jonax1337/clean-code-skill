import csv
import io
from datetime import date

from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member

STATUS_LEFT = "left"

_TIER_BY_LABEL = {
    "casual": CASUAL,
    "regular": REGULAR,
    "associate": ASSOCIATE,
    "resident": RESIDENT,
}


def read_sheet(text: str) -> list[Member]:
    """Read the front desk's CSV export; rows without a name are skipped."""
    members = []
    for row in csv.DictReader(io.StringIO(text)):
        name = row["Name"].strip()
        if not name:
            continue
        members.append(
            Member(
                name=name,
                tier=_TIER_BY_LABEL.get(row["Membership"].strip().lower(), CASUAL),
                joined=date.fromisoformat(row["Joined"].strip()),
                active=row["Status"].strip().lower() != STATUS_LEFT,
            )
        )
    return members
