from datetime import date

from kilnhouse.members import CASUAL, REGULAR, RESIDENT, Member
from kilnhouse.report import membership_report

JOINED = date(2025, 1, 1)


def test_lists_members_and_income_per_membership():
    members = [
        Member("Ana Reis", CASUAL, JOINED),
        Member("Ivo Brandt", REGULAR, JOINED),
        Member("Lena Voss", REGULAR, JOINED),
        Member("Zoë Marsh", RESIDENT, JOINED),
        Member("Tom Ashby", RESIDENT, JOINED, active=False),
    ]

    assert membership_report(members).splitlines() == [
        "membership   members      income",
        "resident           1       95.00",
        "regular            2       84.00",
        "casual             1       15.00",
        "total              4      194.00",
    ]


def test_memberships_nobody_has_are_left_out():
    report = membership_report([Member("Ana Reis", CASUAL, JOINED)])

    assert "resident" not in report
    assert "regular" not in report
