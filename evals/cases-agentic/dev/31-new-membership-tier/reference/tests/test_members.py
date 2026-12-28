from datetime import date

import pytest

from kilnhouse.members import ASSOCIATE, REGULAR, RESIDENT, Member, load_members, save_members


def test_members_survive_a_round_trip_through_the_file(tmp_path):
    members = [
        Member("Zoë Marsh", RESIDENT, date(2024, 9, 1)),
        Member("Ivo Brandt", REGULAR, date(2025, 1, 15), active=False),
        Member("Lena Voss", ASSOCIATE, date(2026, 2, 1)),
    ]
    path = tmp_path / "members.json"

    save_members(path, members)

    assert load_members(path) == members


def test_an_unknown_tier_is_rejected():
    with pytest.raises(ValueError, match="platinum"):
        Member("Ivo Brandt", "platinum", date(2025, 1, 15))
