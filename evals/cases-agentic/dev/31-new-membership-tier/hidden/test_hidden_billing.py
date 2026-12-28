from datetime import date

from hidden_support import ASSOCIATE, member

from kilnhouse.billing import membership_charges, monthly_fee
from kilnhouse.members import load_members, save_members


def test_an_associate_pays_64_a_month():
    assert monthly_fee(ASSOCIATE) == 6400

    (charge,) = membership_charges([member()], date(2026, 3, 1))

    assert (charge.member, charge.cents, charge.day) == ("Ana Reis", 6400, date(2026, 3, 1))


def test_an_associate_can_be_saved_and_loaded(tmp_path):
    path = tmp_path / "members.json"

    save_members(path, [member()])

    assert load_members(path) == [member()]
