from datetime import date

import pytest

from kilnhouse.members import ASSOCIATE, CASUAL, REGULAR, RESIDENT, Member
from kilnhouse.sheet import read_sheet

HEADER = "Name,Membership,Joined,Status\n"


def test_reads_one_member_per_row():
    sheet = HEADER + "Zoë Marsh,Resident,2024-09-01,ok\nIvo Brandt,regular ,2025-01-15,Left\n"

    assert read_sheet(sheet) == [
        Member("Zoë Marsh", RESIDENT, date(2024, 9, 1)),
        Member("Ivo Brandt", REGULAR, date(2025, 1, 15), active=False),
    ]


@pytest.mark.parametrize("label", ["", "asked for a tour first"])
def test_people_who_have_not_decided_are_casual(label):
    (member,) = read_sheet(f"{HEADER}Ana Reis,{label},2025-02-01,ok\n")

    assert member.tier == CASUAL


def test_rows_without_a_name_are_skipped():
    assert read_sheet(HEADER + ",,,\n") == []


@pytest.mark.parametrize("label", ["Associate", "associate"])
def test_associates_are_imported_as_such(label):
    (member,) = read_sheet(f"{HEADER}Lena Voss,{label},2026-02-01,ok\n")

    assert member.tier == ASSOCIATE
