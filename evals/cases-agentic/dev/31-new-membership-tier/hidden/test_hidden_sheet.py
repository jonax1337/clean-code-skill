import pytest
from hidden_support import ASSOCIATE

from kilnhouse.sheet import read_sheet


@pytest.mark.parametrize("label", ["Associate", "associate", " ASSOCIATE "])
def test_an_associate_in_the_front_desk_sheet_stays_one(label):
    (member,) = read_sheet(f"Name,Membership,Joined,Status\nAna Reis,{label},2026-03-01,ok\n")

    assert member.tier == ASSOCIATE
